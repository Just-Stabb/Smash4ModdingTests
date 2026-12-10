// spike_main.cpp: stand-alone test of the smash4_iroh C API (no game).
//
//   smash4_iroh_spike host [options]          prints an invite code, waits for a guest
//   smash4_iroh_spike join CODE [options]     connects to that room
//   smash4_iroh_spike check CODE              checks a code offline
//
// Once connected both sides send datagrams at --rate Hz for --seconds and print, once a second, the
// path (direct / relay), QUIC's RTT, an application-level RTT measured with the datagrams themselves,
// and the loss. Nothing printed contains an IP address: the library never exposes one.
//
// Options:
//   --seconds N      how long to exchange after connecting (default 30)
//   --rate HZ        datagrams per second each way (default 60)
//   --size BYTES     datagram size, >= 32 (default 64; GekkoNet input packets are small)
//   --relay URL      use this relay instead of n0's public ones (both sides must match)
//   --force-relay    no direct UDP: everything goes through the relay
//   --no-discovery   publish nothing to n0's DNS; the code's relay hint is the only route
//   --no-portmap     don't ask the router for a UPnP / NAT-PMP / PCP mapping
//   --wait N         host: give up if no guest within N seconds (default 900)
//   --code-file F    host: also write the code to file F (for scripts)

#include "smash4_iroh.h"

#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <thread>
#include <vector>

#ifdef _WIN32
#include <windows.h>
#include <timeapi.h> // timeBeginPeriod: 1 ms sleeps instead of 15.6 ms (else app_rtt is inflated)
#endif

using Clock = std::chrono::steady_clock;

static_assert(sizeof(S4iStatus) == 96, "S4iStatus must match the Rust struct");

namespace {

struct Options {
    std::string mode;
    std::string code;
    std::string relay;
    std::string code_file;
    int seconds = 30;
    int rate = 60;
    int size = 64;
    int wait = 900;
    uint32_t flags = 0;
};

const char* role_name = "spike";

uint64_t now_us() {
    return (uint64_t)std::chrono::duration_cast<std::chrono::microseconds>(Clock::now().time_since_epoch()).count();
}

const char* path_name(int p) {
    switch (p) {
    case S4I_PATH_DIRECT: return "direct";
    case S4I_PATH_RELAY: return "relay";
    default: return "none";
    }
}

const char* hint_name(int h) {
    switch (h) {
    case 1: return "n0 NA-east";
    case 2: return "n0 NA-west";
    case 3: return "n0 EU";
    case 4: return "n0 Asia-Pacific";
    case 5: return "custom relay";
    default: return "none (discovery only)";
    }
}

void usage() {
    std::printf(
        "usage: smash4_iroh_spike host [options]\n"
        "       smash4_iroh_spike join CODE [options]\n"
        "       smash4_iroh_spike check CODE\n"
        "options: --seconds N --rate HZ --size BYTES --relay URL --force-relay --no-discovery\n"
        "         --no-portmap --wait N --code-file FILE\n");
}

bool parse(int argc, char** argv, Options& o) {
    if (argc < 2) return false;
    o.mode = argv[1];
    int i = 2;
    if (o.mode == "join" || o.mode == "check") {
        // The code may be pasted with spaces: take every argument up to the first option.
        while (i < argc && std::strncmp(argv[i], "--", 2) != 0) o.code += argv[i++];
        if (o.code.empty()) return false;
    } else if (o.mode != "host") {
        return false;
    }
    for (; i < argc; i++) {
        std::string a = argv[i];
        auto next = [&](int& out) {
            if (i + 1 >= argc) return false;
            out = std::atoi(argv[++i]);
            return true;
        };
        if (a == "--seconds") { if (!next(o.seconds)) return false; }
        else if (a == "--rate") { if (!next(o.rate)) return false; }
        else if (a == "--size") { if (!next(o.size)) return false; }
        else if (a == "--wait") { if (!next(o.wait)) return false; }
        else if (a == "--relay") { if (i + 1 >= argc) return false; o.relay = argv[++i]; }
        else if (a == "--code-file") { if (i + 1 >= argc) return false; o.code_file = argv[++i]; }
        else if (a == "--force-relay") o.flags |= S4I_FLAG_FORCE_RELAY;
        else if (a == "--no-discovery") o.flags |= S4I_FLAG_NO_DISCOVERY;
        else if (a == "--no-portmap") o.flags |= S4I_FLAG_NO_PORTMAP;
        else { std::printf("unknown option %s\n", a.c_str()); return false; }
    }
    if (o.rate < 1) o.rate = 1;
    if (o.rate > 1000) o.rate = 1000;
    if (o.size < 32) o.size = 32;
    return true;
}

// Datagram layout (little-endian on both test machines; the spike doesn't byte-swap):
//   0  u32 magic        4  u32 seq           8  u64 send time (sender's clock, us)
//   16 u64 echo time    24 u32 echo hold us  28 u32 flags (1 = last packet)   32.. padding
const uint32_t kMagic = 0x34344D53; // "SM44"

struct Stats {
    uint64_t received = 0;
    int64_t highest_seq = -1;
    uint64_t out_of_order = 0;
    double app_rtt_sum_ms = 0;
    uint64_t app_rtt_n = 0;
    double app_rtt_min_ms = 1e9, app_rtt_max_ms = 0;
    uint64_t last_echo_time = 0;   // peer's send time of the newest packet received
    uint64_t last_echo_recv = 0;   // our clock when it arrived
    bool peer_done = false;
};

void handle_packet(const uint8_t* p, int len, Stats& st) {
    if (len < 32) return;
    uint32_t magic, seq, hold, flags;
    uint64_t sent, echo;
    std::memcpy(&magic, p, 4);
    if (magic != kMagic) return;
    std::memcpy(&seq, p + 4, 4);
    std::memcpy(&sent, p + 8, 8);
    std::memcpy(&echo, p + 16, 8);
    std::memcpy(&hold, p + 24, 4);
    std::memcpy(&flags, p + 28, 4);
    st.received++;
    if ((int64_t)seq > st.highest_seq) st.highest_seq = seq;
    else st.out_of_order++;
    st.last_echo_time = sent;
    st.last_echo_recv = now_us();
    if (flags & 1) st.peer_done = true;
    if (echo != 0) {
        uint64_t now = now_us();
        if (now > echo + hold) {
            double rtt = (double)(now - echo - hold) / 1000.0;
            st.app_rtt_sum_ms += rtt;
            st.app_rtt_n++;
            if (rtt < st.app_rtt_min_ms) st.app_rtt_min_ms = rtt;
            if (rtt > st.app_rtt_max_ms) st.app_rtt_max_ms = rtt;
        }
    }
}

void drain(S4iNet* net, Stats& st, std::vector<uint8_t>& buf) {
    for (;;) {
        int n = s4i_recv(net, buf.data(), (int)buf.size());
        if (n <= 0) {
            if (n < 0) std::printf("[%s] recv error: %s\n", role_name, s4i_error_text(n));
            return;
        }
        handle_packet(buf.data(), n, st);
    }
}

int run(const Options& o) {
    S4iNet* net = s4i_create(o.relay.empty() ? nullptr : o.relay.c_str(), o.flags);
    if (!net) {
        std::printf("[%s] could not create the network object (bad --relay URL?)\n", role_name);
        return 2;
    }
    std::printf("[%s] %s; relay: %s%s%s%s\n", role_name, s4i_version(), o.relay.empty() ? "n0 public relays" : "custom",
                (o.flags & S4I_FLAG_FORCE_RELAY) ? "; FORCED RELAY-ONLY" : "",
                (o.flags & S4I_FLAG_NO_DISCOVERY) ? "; no discovery" : "",
                (o.flags & S4I_FLAG_NO_PORTMAP) ? "; no port mapping" : "");
    std::fflush(stdout);

    S4iStatus s{};
    auto t_start = Clock::now();
    if (o.mode == "host") {
        int r = s4i_host(net);
        if (r != S4I_OK) { std::printf("[host] host failed: %s\n", s4i_error_text(r)); s4i_close(net); return 2; }
        char code[S4I_CODE_BUFFER];
        for (;;) {
            r = s4i_get_code(net, code, sizeof code);
            if (r == S4I_OK) break;
            if (r != S4I_PENDING) { std::printf("[host] could not open the room: %s\n", s4i_error_text(r)); s4i_close(net); return 2; }
            std::this_thread::sleep_for(std::chrono::milliseconds(50));
        }
        s4i_status(net, &s);
        double ms = std::chrono::duration<double, std::milli>(Clock::now() - t_start).count();
        std::printf("[host] room open after %.0f ms; code relay hint: %s\n", ms, hint_name(s.relay_hint));
        std::printf("[host] send this code to your friend:\n\nCODE %s\n\n", code);
        std::printf("[host] they run:  smash4_iroh_spike join %s\n", code);
        std::fflush(stdout);
        if (!o.code_file.empty()) {
            if (FILE* f = std::fopen(o.code_file.c_str(), "w")) { std::fprintf(f, "%s\n", code); std::fclose(f); }
        }
        std::printf("[host] waiting for the guest...\n");
        std::fflush(stdout);
    } else {
        int r = s4i_join(net, o.code.c_str());
        if (r != S4I_OK) { std::printf("[guest] %s\n", s4i_error_text(r)); s4i_close(net); return 2; }
        std::printf("[guest] connecting...\n");
        std::fflush(stdout);
    }

    // Wait for the connection.
    auto t_wait = Clock::now();
    int wait_limit = o.mode == "host" ? o.wait : 40;
    for (;;) {
        s4i_status(net, &s);
        if (s.state == S4I_STATE_CONNECTED) break;
        if (s.state == S4I_STATE_FAILED || s.state == S4I_STATE_CLOSED) {
            std::printf("[%s] failed: %s\n", role_name, s4i_error_text(s.error));
            std::printf("RESULT role=%s connected=no error=\"%s\"\n", role_name, s4i_error_text(s.error));
            s4i_close(net);
            return 1;
        }
        if (std::chrono::duration_cast<std::chrono::seconds>(Clock::now() - t_wait).count() > wait_limit) {
            std::printf("[%s] gave up waiting\nRESULT role=%s connected=no error=\"wait limit\"\n", role_name, role_name);
            s4i_close(net);
            return 1;
        }
        std::this_thread::sleep_for(std::chrono::milliseconds(10));
    }
    double connect_ms = std::chrono::duration<double, std::milli>(Clock::now() - t_wait).count();
    std::printf("[%s] connected in %.0f ms, started on %s, now %s (QUIC RTT %.1f ms, max datagram %d bytes)\n", role_name, connect_ms,
                path_name(s.first_path), path_name(s.path), s.rtt_us / 1000.0, s.max_datagram);
    std::fflush(stdout);

    // Exchange. first_path is the path the connection started on (from the library, so an
    // upgrade that happened before this program's first poll still counts).
    Stats st;
    std::vector<uint8_t> rxbuf(65536), pkt((size_t)o.size, 0);
    int first_path = s.first_path, last_path = s.path;
    int min_max_datagram = s.max_datagram;
    uint32_t seq = 0;
    uint64_t send_fail = 0;
    double rtt_sum = 0; int rtt_n = 0;
    auto period = std::chrono::microseconds(1000000 / o.rate);
    auto t0 = Clock::now();
    auto next_send = t0;
    auto next_print = t0 + std::chrono::seconds(1);
    auto t_end = t0 + std::chrono::seconds(o.seconds);
    bool closed_early = false;
    while (Clock::now() < t_end) {
        drain(net, st, rxbuf);
        s4i_status(net, &s);
        if (s.state != S4I_STATE_CONNECTED) { closed_early = true; break; }
        if (s.path != last_path && s.path != S4I_PATH_NONE) {
            std::printf("[%s] path changed: %s -> %s (%d ms after connecting)\n", role_name, path_name(last_path),
                        path_name(s.path), s.ms_connected);
            last_path = s.path;
        }
        if (s.max_datagram > 0 && s.max_datagram < min_max_datagram) min_max_datagram = s.max_datagram;
        auto now = Clock::now();
        if (now >= next_send) {
            uint64_t t = now_us();
            uint64_t echo = st.last_echo_time;
            uint32_t hold = echo ? (uint32_t)(t - st.last_echo_recv) : 0;
            uint32_t flags = 0;
            std::memcpy(pkt.data(), &kMagic, 4);
            std::memcpy(pkt.data() + 4, &seq, 4);
            std::memcpy(pkt.data() + 8, &t, 8);
            std::memcpy(pkt.data() + 16, &echo, 8);
            std::memcpy(pkt.data() + 24, &hold, 4);
            std::memcpy(pkt.data() + 28, &flags, 4);
            int r = s4i_send(net, pkt.data(), (int)pkt.size());
            if (r != S4I_OK) { if (send_fail++ < 3) std::printf("[%s] send: %s\n", role_name, s4i_error_text(r)); }
            seq++;
            next_send += period;
            if (now - next_send > std::chrono::milliseconds(200)) next_send = now; // don't burst after a stall
        }
        if (now >= next_print) {
            next_print += std::chrono::seconds(1);
            if (s.rtt_us >= 0) { rtt_sum += s.rtt_us / 1000.0; rtt_n++; }
            uint64_t expected = st.highest_seq >= 0 ? (uint64_t)st.highest_seq + 1 : 0;
            double loss = expected ? 100.0 * (double)(expected - std::min<uint64_t>(st.received, expected)) / (double)expected : 0;
            double app = st.app_rtt_n ? st.app_rtt_sum_ms / (double)st.app_rtt_n : -1;
            long secs = (long)std::chrono::duration_cast<std::chrono::seconds>(now - t0).count();
            std::printf("[%s] t=%2lds path=%-6s rtt=%6.1fms app_rtt=%6.1fms sent=%u recv=%llu loss=%.1f%% paths=%d maxdgram=%d\n",
                        role_name, secs, path_name(s.path), s.rtt_us / 1000.0, app, seq,
                        (unsigned long long)st.received, loss, s.num_paths, s.max_datagram);
            std::fflush(stdout);
        }
        auto wake = std::min(next_send, next_print);
        auto cap = Clock::now() + std::chrono::milliseconds(2);
        std::this_thread::sleep_until(std::min(wake, cap));
    }

    // Tell the peer we're done, give its last packets time to arrive.
    if (!closed_early) {
        for (int k = 0; k < 5; k++) {
            uint32_t flags = 1, hold = 0;
            uint64_t t = now_us(), echo = 0;
            std::memcpy(pkt.data() + 4, &seq, 4);
            std::memcpy(pkt.data() + 16, &echo, 8);
            std::memcpy(pkt.data() + 24, &hold, 4);
            std::memcpy(pkt.data() + 8, &t, 8);
            std::memcpy(pkt.data() + 28, &flags, 4);
            s4i_send(net, pkt.data(), (int)pkt.size());
            seq++;
            std::this_thread::sleep_for(std::chrono::milliseconds(20));
        }
        auto linger = Clock::now() + std::chrono::milliseconds(1500);
        while (Clock::now() < linger && !st.peer_done) {
            drain(net, st, rxbuf);
            std::this_thread::sleep_for(std::chrono::milliseconds(5));
        }
        drain(net, st, rxbuf);
    }
    s4i_status(net, &s);

    // The peer's last 5 packets carry the done flag; count up to the highest sequence seen.
    uint64_t expected = st.highest_seq >= 0 ? (uint64_t)st.highest_seq + 1 : 0;
    double loss = expected ? 100.0 * (double)(expected - std::min<uint64_t>(st.received, expected)) / (double)expected : 0;
    double app = st.app_rtt_n ? st.app_rtt_sum_ms / (double)st.app_rtt_n : -1;
    std::printf("\n[%s] summary: first path %s, final path %s, %s\n", role_name, path_name(first_path), path_name(s.path),
                s.ever_direct ? "went direct" : "never direct (relay only)");
    if (s.ever_direct)
        std::printf("[%s] relay -> direct: %s (%d ms after connecting)\n", role_name,
                    first_path == S4I_PATH_RELAY ? "upgraded" : "direct from the start", s.ms_to_direct);
    std::printf("[%s] QUIC RTT avg %.1f ms; app RTT avg %.1f / min %.1f / max %.1f ms (%llu samples)\n", role_name,
                rtt_n ? rtt_sum / rtt_n : -1.0, app, st.app_rtt_n ? st.app_rtt_min_ms : -1.0,
                st.app_rtt_n ? st.app_rtt_max_ms : -1.0, (unsigned long long)st.app_rtt_n);
    std::printf("[%s] sent %u, received %llu of %llu (loss %.2f%%), out of order %llu, queue drops %llu, QUIC lost packets %llu\n",
                role_name, seq, (unsigned long long)st.received, (unsigned long long)expected, loss,
                (unsigned long long)st.out_of_order, (unsigned long long)s.dropped_rx,
                (unsigned long long)s.quic_lost_packets);
    std::printf("RESULT role=%s connected=yes connect_ms=%.0f first_path=%s final_path=%s upgraded=%s ms_to_direct=%d "
                "quic_rtt_ms=%.1f app_rtt_ms=%.1f loss_pct=%.2f received=%llu expected=%llu min_max_datagram=%d closed_early=%s\n",
                role_name, connect_ms, path_name(first_path), path_name(s.path),
                (s.ever_direct && first_path == S4I_PATH_RELAY) ? "yes" : "no", s.ms_to_direct,
                rtt_n ? rtt_sum / rtt_n : -1.0, app, loss, (unsigned long long)st.received,
                (unsigned long long)expected, min_max_datagram, closed_early ? "yes" : "no");
    std::fflush(stdout);
    s4i_close(net);
    return (!closed_early && expected > 0 && loss < 5.0) ? 0 : 1;
}

} // namespace

int main(int argc, char** argv) {
    Options o;
    if (!parse(argc, argv, o)) { usage(); return 2; }
#ifdef _WIN32
    timeBeginPeriod(1);
#endif
    if (o.mode == "check") {
        int r = s4i_check_code(o.code.c_str());
        std::printf("%s\n", r == S4I_OK ? "code OK" : s4i_error_text(r));
        return r == S4I_OK ? 0 : 1;
    }
    role_name = o.mode == "host" ? "host" : "guest";
    return run(o);
}
