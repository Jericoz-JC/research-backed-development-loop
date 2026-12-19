// Fixture-only interoperability check. The key and IV are public test values.
package main

import (
	"bytes"
	"crypto/aes"
	"crypto/cipher"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"os"
)

func failIf(err error) {
	if err != nil {
		panic(err)
	}
}

func main() {
	data, err := os.ReadFile("nist-5.json")
	failIf(err)
	var vector map[string]string
	failIf(json.Unmarshal(data, &vector))
	field := func(name string, size int) []byte {
		b, err := hex.DecodeString(vector[name])
		failIf(err)
		if len(b) != size {
			panic("unexpected length for " + name)
		}
		return b
	}
	block, err := aes.NewCipher(field("key", 16))
	failIf(err)
	gcm, err := cipher.NewGCM(block)
	failIf(err)
	iv, aad, pt := field("iv", 12), field("aad", 20), field("plaintext", 60)
	expected := append(field("ciphertext", 60), field("tag", 16)...)
	sealed := gcm.Seal(nil, iv, pt, aad)
	if !bytes.Equal(sealed, expected) {
		panic("Go output differs from the published vector")
	}
	opened, err := gcm.Open(nil, iv, expected, aad)
	failIf(err)
	if !bytes.Equal(opened, pt) {
		panic("Go plaintext differs from the published vector")
	}
	fmt.Printf("%x\n", sealed)
}
