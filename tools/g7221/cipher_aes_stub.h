/* Stand-in for vgmstream's util/cipher_aes.h (not vendored): the BNSF files read here are not encrypted (their sfmt
 * flags are 0), so g7221_set_key is never called and the AES calls are never reached. */
#ifndef _CIPHER_AES_STUB_H
#define _CIPHER_AES_STUB_H
#include <stdint.h>
typedef struct aes_handle_t aes_handle_t;
static inline aes_handle_t* aes_init_192_ecb(void) { return NULL; }
static inline void aes_set_key(aes_handle_t* h, const uint8_t* key) { (void)h; (void)key; }
static inline void aes_decrypt(aes_handle_t* h, uint8_t* block) { (void)h; (void)block; }
static inline void aes_free(aes_handle_t* h) { (void)h; }
#endif
