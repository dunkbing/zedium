<img src="icon/zedium.svg" width="96" alt="">

# zedium

[Zed](https://github.com/zed-industries/zed) without telemetry, AI and collaboration.

## Build

Install [Zed's build dependencies](https://zed.dev/docs/development), then:

```bash
./prepare.sh
```

```bash
./build.sh
```

The app is `target/release/zedium`.

## Change something

Edit and commit in `zed/`, then run `./export.sh` to update `patches/`. To drop whole crates or files, add them to `remove.txt`.

To move to a new Zed release, change `upstream.conf` and run `./prepare.sh` again.

## License

GPL-3.0-or-later, same as Zed. Not affiliated with Zed Industries.
