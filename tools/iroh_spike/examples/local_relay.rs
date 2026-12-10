//! A local iroh relay over plain HTTP, for the loopback tests (no internet needed).
//!
//!     cargo run --example local_relay -- [PORT]
//!
//! Prints `RELAY_URL http://127.0.0.1:PORT` and serves until killed.
use iroh_relay::server::{RelayConfig, RelayUrls, Server, ServerConfig};

#[tokio::main]
async fn main() {
    let port: u16 = std::env::args().nth(1).and_then(|p| p.parse().ok()).unwrap_or(0);
    let listener = std::net::TcpListener::bind(("127.0.0.1", port)).expect("bind relay port");
    let port = listener.local_addr().expect("local addr").port();
    let url = format!("http://127.0.0.1:{port}");
    let mut relay = RelayConfig::from_http_listener(listener).expect("relay config");
    relay.relay_urls = Some(RelayUrls::new([url.parse().expect("url")]).expect("relay urls"));
    let mut config = ServerConfig::default();
    config.relay = Some(relay);
    let server = Server::spawn(config).await.expect("spawn relay");
    println!("RELAY_URL {url}");
    use std::io::Write;
    std::io::stdout().flush().ok();
    let _ = tokio::signal::ctrl_c().await;
    drop(server);
}
