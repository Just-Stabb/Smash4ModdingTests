/* smash4_iroh.h: C API of the smash4_iroh static library (Rust, iroh 1.6.0).
 *
 * Peer-to-peer QUIC between two players (0173: or a mesh of up to S4I_MAX_PEERS + 1, below), dialed by an invite code that holds the host's iroh
 * endpoint id (a public key) and a room nonce, never an IP address. iroh hole-punches a direct UDP
 * path and falls back to a relay (n0's free public relays by default).
 *
 * Threading: the library runs its own network threads (a tokio runtime with 2 workers). Every
 * function below returns promptly and may be called each frame from the game thread; only
 * s4i_close() waits, for at most about half a second. A handle may be used from several threads,
 * but s4i_close() must not race with other calls on the same handle.
 *
 * Nothing in this API returns or logs an IP address.
 */
#ifndef SMASH4_IROH_H
#define SMASH4_IROH_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Result codes. >= 0: success / state, < 0: error. s4i_error_text() gives a sentence. */
#define S4I_OK 0
#define S4I_PENDING 1            /* not ready yet (e.g. the code while the room starts) */
#define S4I_ERR_INVALID_ARG -1
#define S4I_ERR_BAD_STATE -2
#define S4I_ERR_CODE_LENGTH -3   /* the code isn't 60 letters / digits */
#define S4I_ERR_CODE_CHAR -4
#define S4I_ERR_CODE_CHECKSUM -5 /* a typo */
#define S4I_ERR_CODE_VERSION -6
#define S4I_ERR_NOT_CONNECTED -7
#define S4I_ERR_TOO_BIG -8       /* datagram larger than the path allows (see max_datagram) */
#define S4I_ERR_BUFFER_SMALL -9
#define S4I_ERR_BIND_FAILED -10
#define S4I_ERR_CONNECT_FAILED -11
#define S4I_ERR_ROOM_GONE -12    /* the host is there but the room nonce doesn't match (old code) */
#define S4I_ERR_TIMEOUT -13      /* couldn't reach the host within 30 s */
#define S4I_ERR_PEER_CLOSED -14
#define S4I_ERR_CONNECTION_LOST -15
#define S4I_ERR_RELAY_MISMATCH -16 /* the code names a custom relay but none is configured here */
#define S4I_ERR_RUNTIME -17
#define S4I_ERR_NOT_FRIEND_CODE -18 /* 0213: a room invite code where a Friend Code is wanted */
#define S4I_ERR_OWN_CODE -19        /* 0213: this player's own Friend Code */
#define S4I_ERR_LIST_FULL -20       /* 0213: the friend list is full (S4F_MAX_FRIENDS) */

/* s4i_create flags */
#define S4I_FLAG_FORCE_RELAY 1u  /* no direct UDP at all: every packet goes through the relay */
#define S4I_FLAG_NO_DISCOVERY 2u /* publish nothing to n0's DNS, look nothing up (code's relay hint only) */
#define S4I_FLAG_NO_PORTMAP 4u   /* don't ask the router for a UPnP / NAT-PMP / PCP port mapping */

/* S4iStatus.state */
#define S4I_STATE_IDLE 0
#define S4I_STATE_STARTING 1   /* host: opening the room, code not ready */
#define S4I_STATE_WAITING 2    /* host: code ready, waiting for the guest */
#define S4I_STATE_CONNECTING 3 /* guest: dialing */
#define S4I_STATE_CONNECTED 4
#define S4I_STATE_CLOSED 5     /* ended; error says why (PEER_CLOSED, CONNECTION_LOST, or OK = we closed) */
#define S4I_STATE_FAILED 6     /* couldn't open / connect; error says why */

/* S4iStatus.role */
#define S4I_ROLE_NONE 0
#define S4I_ROLE_HOST 1
#define S4I_ROLE_GUEST 2

/* S4iStatus.path: the path QUIC currently sends on */
#define S4I_PATH_NONE 0
#define S4I_PATH_RELAY 1
#define S4I_PATH_DIRECT 2

/* Invite code: 60 base32 characters in 12 groups of 5 with dashes = 71 characters (+ NUL). */
#define S4I_CODE_BUFFER 80

typedef struct S4iNet S4iNet;

typedef struct S4iStatus {
    int32_t state;         /* S4I_STATE_* */
    int32_t role;          /* S4I_ROLE_* */
    int32_t path;          /* S4I_PATH_* */
    int32_t rtt_us;        /* RTT of the current path in microseconds, -1 if unknown */
    int32_t max_datagram;  /* largest datagram s4i_send accepts right now (bytes), 0 if not connected */
    int32_t ever_direct;   /* 1 once a direct path has been used */
    int32_t ms_to_direct;  /* ms from connecting to the first direct path, -1 if never */
    int32_t ms_connected;  /* ms since the connection was made, -1 if not connected */
    int32_t num_paths;     /* open network paths (relay + direct candidates) */
    int32_t path_switches; /* times the current path changed type (relay <-> direct) */
    int32_t first_path;    /* S4I_PATH_* the connection started on (RELAY then ever_direct = upgraded) */
    int32_t reserved;
    int32_t error;         /* S4I_ERR_* when state is CLOSED / FAILED */
    int32_t relay_hint;    /* relay named by the code: 0 none, 1-4 n0 (NA east, NA west, EU, AP), 5 custom */
    uint64_t sent;         /* datagrams handed to QUIC */
    uint64_t received;     /* datagrams received (including ones dropped from a full queue) */
    uint64_t dropped_rx;   /* received datagrams dropped because the queue (4096) was full */
    uint64_t send_errors;
    uint64_t quic_lost_packets; /* QUIC packets declared lost (all paths) */
} S4iStatus;

/* Creates a network object (starts its threads; opens nothing yet). relay_url: NULL for n0's
 * public relays, or e.g. "https://relay.example.org" (both players must use the same one).
 * Returns NULL on a bad URL or if the threads can't start. */
S4iNet* s4i_create(const char* relay_url, uint32_t flags);

/* Host: opens a new room (a new endpoint key and room nonce; any earlier room / connection is
 * closed, so its code stops working). Poll s4i_get_code() for the code. */
int s4i_host(S4iNet* net);

/* Host: copies the invite code (NUL-terminated) into buf. S4I_PENDING until the room is ready
 * (usually under a second; at most ~10 s when no relay can be reached). */
int s4i_get_code(S4iNet* net, char* buf, int cap);

/* Guest: starts connecting to the room in code (dashes, spaces and case are ignored). Returns at
 * once: S4I_OK, or a code error. Watch s4i_status() for CONNECTED / FAILED. */
int s4i_join(S4iNet* net, const char* code);

/* Validates a code (length, characters, checksum) without any network. */
int s4i_check_code(const char* code);

/* Sends one unreliable, unordered datagram (QUIC DATAGRAM frame). Never blocks. If QUIC's send
 * buffer is full the oldest queued datagram is dropped. */
int s4i_send(S4iNet* net, const void* data, int len);

/* Receives one datagram: returns its length, 0 if none is waiting, or < 0 on error. Never blocks.
 * S4I_ERR_BUFFER_SMALL leaves the datagram queued (a buffer of 65536 bytes always fits). */
int s4i_recv(S4iNet* net, void* buf, int cap);

int s4i_status(S4iNet* net, S4iStatus* out);

/* ---- Mesh mode (patch 0173: up to 4 players, every PC connected to every other; docs/rollback-4p.md) ----
 * One endpoint, several connections, each with its own index, receive queue and status. Every PC of the room opens its own room
 * (s4i_set_max_peers, then s4i_host: its own code); the host's code is the one the players share, the host hands the guests' codes
 * to the others over its connections, and each guest dials the codes it is given (s4i_dial). The functions above (s4i_send,
 * s4i_recv, s4i_status) keep their one-connection meaning: in mesh mode s4i_status is the room's (STARTING / WAITING / FAILED). */
#define S4I_MAX_PEERS 8

/* How many connections the room takes, 1 - S4I_MAX_PEERS (before s4i_host). 1, the default: one guest per room (the 2-player
 * rooms above). More: mesh mode. */
int s4i_set_max_peers(S4iNet* net, int n);

/* Mesh mode, a room open (s4i_host called): connects to another endpoint's code. Returns the new connection's index (>= 0) at
 * once; s4i_peer_status says when it is CONNECTED or FAILED. Errors: a code error, S4I_ERR_BAD_STATE (not mesh mode, no room, or
 * every connection taken), S4I_ERR_RELAY_MISMATCH. */
int s4i_dial(S4iNet* net, const char* code);

/* Mesh mode: the connections made or being made; their indices 0 .. count - 1 stay theirs for the room (a closed one keeps its
 * place). Accepted connections get an index when their handshake finishes. */
int s4i_peer_count(S4iNet* net);

/* One connection's status (role: S4I_ROLE_HOST when this room accepted it, S4I_ROLE_GUEST when this side dialed it). */
int s4i_peer_status(S4iNet* net, int peer, S4iStatus* out);

/* s4i_send / s4i_recv on one connection. */
int s4i_send_to(S4iNet* net, int peer, const void* data, int len);
int s4i_recv_from(S4iNet* net, int peer, void* buf, int cap);

/* ---- Friend Codes (patch 0213, docs/friend-codes.md) ----
 * One long-lived endpoint per Cemu run with the player's persistent secret key (32 bytes the caller keeps: s4f_new_secret once).
 * Its Friend Code (60 characters as the invite code, version 2: the key's public half, no address) is permanent. The service
 * dials the friends in its list and accepts only them (anyone else is closed: "not added"), so two players are connected only
 * when both added each other. Relay only: no IP address of this player reaches anyone through it. Each connection carries this
 * side's presence and profile blobs (opaque here; Cemu's Smash4Friends fills them), resent on change and every 10 s. */
#define S4F_MAX_FRIENDS 100
#define S4F_MAX_PROFILE 512
#define S4F_MAX_PRESENCE 256
/* 0225: the largest profile picture (an opaque blob: Cemu's 64 x 64 PNG), sent to each friend on a QUIC stream once per connection
 * and when it changes (a build before 0225 never reads the stream: its connection goes on unchanged) */
#define S4F_MAX_PICTURE 65536

/* S4fStatus.state */
#define S4F_SVC_STARTING 1
#define S4F_SVC_ONLINE 2     /* the relay is reached: friends can reach this player */
#define S4F_SVC_NO_RELAY 3   /* no relay reached yet (offline / blocked); it keeps trying */
#define S4F_SVC_CLOSED 5
#define S4F_SVC_FAILED 6     /* error says why */

/* S4fFriend.state */
#define S4F_OFFLINE 0        /* not reached; asked again with a back-off (5 s doubling to 60 s) */
#define S4F_CONNECTING 1     /* connected, their first state not come yet */
#define S4F_PENDING 2        /* reached, but they haven't added this player's code (or removed it); asked every 60 s */
#define S4F_ONLINE 3         /* mutual friends, connected: profile / presence current */

/* S4fFriend.reason: the last close code (> 0) or S4I_ERR_* (< 0) */
#define S4F_CLOSE_NOT_ADDED 2
#define S4F_CLOSE_REMOVED 3
#define S4F_CLOSE_DUPLICATE 4
#define S4F_CLOSE_BYE 5
#define S4F_CLOSE_BAD 6

typedef struct S4fNet S4fNet;

typedef struct S4fStatus {
    int32_t state;     /* S4F_SVC_* */
    int32_t error;
    int32_t friends;
    int32_t online;
    int32_t pending;
    uint32_t refused;  /* connections refused: their code isn't in this list */
    uint32_t updates;  /* counts up when anything s4f_friend gives changed */
    uint32_t incoming; /* 0216: players who added this code and aren't in this list (distinct; the window shows the count only) */
} S4fStatus;

typedef struct S4fFriend {
    int32_t state;        /* S4F_OFFLINE .. S4F_ONLINE */
    int32_t rtt_ms;       /* -1 when not connected */
    int32_t seconds;      /* since state changed */
    int32_t reason;
    int32_t profile_len;
    int32_t presence_len;
    uint32_t updates;
    uint32_t connections;
    char code[80];        /* the friend's code, printed form */
    uint8_t profile[S4F_MAX_PROFILE];
    uint8_t presence[S4F_MAX_PRESENCE];
} S4fFriend;

/* 32 random bytes: a new secret key (keep it: the Friend Code is its public half). */
int s4f_new_secret(uint8_t* out32);
/* The Friend Code of a secret key, without any network. custom_relay: the code names the configured relay (hint 5). */
int s4f_code_for_secret(const uint8_t* secret32, int custom_relay, char* buf, int cap);
/* OK, or a code error (S4I_ERR_NOT_FRIEND_CODE for a room invite code). No network. */
int s4f_check_code(const char* code);
/* The code's printed form (upper case, 12 groups of 5 with dashes): two spellings of one code compare equal after it. */
int s4f_normalize_code(const char* code, char* buf, int cap);
/* Starts the service (its threads, the endpoint, the relay). relay_url: NULL for n0's relays and discovery. flags: S4I_FLAG_NO_DISCOVERY
 * (the tests). NULL on a bad URL / no threads. */
S4fNet* s4f_create(const uint8_t* secret32, const char* relay_url, uint32_t flags);
int s4f_my_code(S4fNet* net, char* buf, int cap);
/* OK (also when already in the list), a code error, S4I_ERR_OWN_CODE, S4I_ERR_LIST_FULL, S4I_ERR_RELAY_MISMATCH. */
int s4f_add(S4fNet* net, const char* code);
/* OK, or S4I_ERR_INVALID_ARG when not in the list. A connection with them is closed (they see this player pending). */
int s4f_remove(S4fNet* net, const char* code);
int s4f_set_profile(S4fNet* net, const void* data, int len);
int s4f_set_presence(S4fNet* net, const void* data, int len);
/* The retry delays (ms; the tests shorten them): unreachable min doubling to max, pending every pending_ms. */
int s4f_set_retry(S4fNet* net, uint32_t min_ms, uint32_t max_ms, uint32_t pending_ms);
int s4f_status(S4fNet* net, S4fStatus* out);
int s4f_friend_count(S4fNet* net);
int s4f_friend(S4fNet* net, int i, S4fFriend* out);
/* 0225: this player's profile picture (at most S4F_MAX_PICTURE bytes; len 0: none). OK, or S4I_ERR_TOO_BIG. */
int s4f_set_picture(S4fNet* net, const void* data, int len);
/* 0225: friend i's picture: its length (0: none; more than cap: nothing copied, call again with a buffer that large) or an error;
 * *updates (may be NULL) counts the pictures taken from them (changes when the picture does). */
int s4f_friend_picture(S4fNet* net, int i, void* buf, int cap, uint32_t* updates);
/* Closes every connection (friends see this player offline at once) and frees the object. Waits at most ~0.5 s. */
void s4f_close(S4fNet* net);

/* Closes the connection / room and frees the object. Waits at most ~0.5 s so the peer sees a
 * clean close. net may be NULL. */
void s4i_close(S4iNet* net);

/* Static text for a result code (never NULL). */
const char* s4i_error_text(int code);

const char* s4i_version(void);

#ifdef __cplusplus
}
#endif

#endif /* SMASH4_IROH_H */
