# When a round trip hides a wire-format bug

A Go service and a Node client must agree about the bytes for one encrypted message. A round trip through the same serializer can miss a mistake shared by its writer and reader.

Run `python -B examples/gcm-interop/check.py` from the repository root. This uses the standard libraries in Go and Node. The recorded check used Go 1.25.5 and Node 24.12.0. For the serialization control alone, add `--layout-only`. That mode needs only Python and does not exercise encryption.

## What counts as agreement

The [fixture](nist-5.json) transcribes the inputs and outputs of [NIST GCM-AES128 example 5, pages 7–8](https://csrc.nist.gov/CSRC/media/Projects/Cryptographic-Standards-and-Guidelines/documents/examples/AES_GCM.pdf#page=7). It includes 60 bytes of plaintext, 20 bytes of additional authenticated data and a 16-byte tag. The last plaintext block is partial. These are public test values. Never use the example key or IV for real messages. Follow the [nonce requirements for your library](https://pkg.go.dev/crypto/cipher#AEAD) for any application.

The [Web Crypto AES-GCM specification](https://www.w3.org/TR/WebCryptoAPI/#aes-gcm-operations) places the authentication tag after the ciphertext. Compare the resulting 76 bytes with an expectation computed from the published fields. Check the recovered plaintext independently against the published plaintext.

| Check | Observation | Decision |
| --- | --- | --- |
| Pack the tag first, then unpack it using the same mistaken convention | All fields survive the round trip | Insufficient check |
| Compare that layout to the specified bytes | The bytes differ | Reject the layout |
| [Go AES-GCM](vector.go) and [Node Web Crypto](vector.mjs) | Both produced the exact ciphertext and tag, then recovered the expected plaintext from the fixture | Pass for this example |

The [driver](check.py) takes no user keys or messages. It runs two library checks and a serialization control. This is one example of functional interoperability. It says nothing about security certification, key management, other inputs or production implementations.
