//! Zedium stub: events are type-checked and then thrown away.
//!
//! Upstream calls `telemetry::event!` in about 190 places. Keeping the macro
//! means none of them need a patch. The arguments are never evaluated.
pub use serde_json;
pub use telemetry_events::FlexibleEvent as Event;

#[macro_export]
macro_rules! event {
    ($name:expr) => {{
        if false {
            let _ = &$name;
        }
    }};
    ($name:expr, $($key:ident $(= $value:expr)?),+ $(,)?) => {{
        if false {
            let _ = &$name;
            $( let _ = &$crate::serialize_property!($key $(= $value)?); )+
        }
    }};
}

#[macro_export]
macro_rules! serialize_property {
    ($key:ident) => {
        $key
    };
    ($key:ident = $value:expr) => {
        $value
    };
}

pub fn send_event(_: Event) {}

#[cfg(test)]
mod tests {
    #[test]
    fn arguments_are_not_evaluated() {
        fn property() -> &'static str {
            panic!("telemetry evaluated a property")
        }
        crate::event!("Something Happened", value = property());
    }
}
