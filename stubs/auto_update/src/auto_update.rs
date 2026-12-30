//! Zedium stub: there is no updater.
//!
//! What is left is the download of the server binary for SSH and WSL remotes,
//! which upstream keeps in this crate. It runs only when the user connects to a
//! remote. The request carries the platform and version, and no user ids.
use anyhow::{Context as _, Result};
use client::Client;
use gpui::{AsyncApp, actions};
use http_client::{HttpClient, HttpClientWithUrl};
use release_channel::ReleaseChannel;
use semver::Version;
use serde::{Deserialize, Serialize};
use smol::io::AsyncReadExt as _;
use std::{path::PathBuf, sync::Arc};

actions!(
    auto_update,
    [
        /// Dismisses the activity indicator's error message.
        DismissMessage,
    ]
);

#[derive(Serialize)]
struct AssetQuery<'a> {
    asset: &'a str,
    os: &'a str,
    arch: &'a str,
}

#[derive(Deserialize)]
struct ReleaseAsset {
    version: String,
    url: String,
}

pub struct AutoUpdater;

impl AutoUpdater {
    pub async fn download_remote_server_release(
        release_channel: ReleaseChannel,
        version: Option<Version>,
        os: &str,
        arch: &str,
        set_status: impl Fn(&str, &mut AsyncApp) + Send + 'static,
        cx: &mut AsyncApp,
    ) -> Result<PathBuf> {
        set_status("Fetching remote server release", cx);
        let http = cx.update(|cx| Client::global(cx).http_client());
        let release = remote_server_asset(&http, release_channel, version, os, arch).await?;

        let dir = paths::remote_servers_dir()
            .join(release_channel.dev_name())
            .join(format!("{os}-{arch}"));
        smol::fs::create_dir_all(&dir).await?;
        let path = dir.join(format!("{}.gz", release.version));

        if smol::fs::metadata(&path).await.is_err() {
            log::info!("downloading remote server {os} {arch} {}", release.version);
            set_status("Downloading remote server", cx);
            let mut response = http.get(&release.url, Default::default(), true).await?;
            anyhow::ensure!(
                response.status().is_success(),
                "failed to download remote server release: {:?}",
                response.status()
            );
            // Write next to the target so that the rename is atomic.
            let temp = tempfile::Builder::new().tempfile_in(&dir)?;
            let mut file = smol::fs::File::create(temp.path()).await?;
            smol::io::copy(response.body_mut(), &mut file).await?;
            file.sync_all().await?;
            temp.persist(&path)?;
        }
        Ok(path)
    }

    pub async fn get_remote_server_release_url(
        release_channel: ReleaseChannel,
        version: Option<Version>,
        os: &str,
        arch: &str,
        cx: &mut AsyncApp,
    ) -> Result<Option<String>> {
        let http = cx.update(|cx| Client::global(cx).http_client());
        let release = remote_server_asset(&http, release_channel, version, os, arch).await?;
        Ok(Some(release.url))
    }
}

async fn remote_server_asset(
    http: &Arc<HttpClientWithUrl>,
    release_channel: ReleaseChannel,
    version: Option<Version>,
    os: &str,
    arch: &str,
) -> Result<ReleaseAsset> {
    let version = match version {
        Some(version) => {
            Version::new(version.major, version.minor, version.patch).to_string()
        }
        None => "latest".to_string(),
    };
    let url = http.build_zed_cloud_url_with_query(
        &format!("/releases/{}/{version}/asset", release_channel.dev_name()),
        AssetQuery {
            asset: "zed-remote-server",
            os,
            arch,
        },
    )?;
    let mut response = http.get(url.as_str(), Default::default(), true).await?;
    let mut body = Vec::new();
    response.body_mut().read_to_end(&mut body).await?;
    anyhow::ensure!(
        response.status().is_success(),
        "failed to fetch remote server release: {}",
        String::from_utf8_lossy(&body)
    );
    serde_json::from_slice(&body).context("unexpected remote server release response")
}
