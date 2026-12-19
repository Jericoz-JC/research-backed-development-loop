// Fixture-only interoperability check. The key and IV are public test values.
import assert from 'node:assert/strict';
import { webcrypto } from 'node:crypto';
import { readFile } from 'node:fs/promises';

const vector = JSON.parse(await readFile(new URL('nist-5.json', import.meta.url), 'utf8'));
function field(name, size) {
  const raw = vector[name];
  assert.match(raw, /^[0-9a-f]+$/);
  assert.equal(raw.length, 2 * size);
  return Buffer.from(raw, 'hex');
}

const key = await webcrypto.subtle.importKey('raw', field('key', 16), 'AES-GCM', false,
  ['encrypt', 'decrypt']);
const settings = {
  name: 'AES-GCM',
  iv: field('iv', 12),
  additionalData: field('aad', 20),
  tagLength: 128,
};
const plaintext = field('plaintext', 60);
const expected = Buffer.concat([field('ciphertext', 60), field('tag', 16)]);
const sealed = Buffer.from(await webcrypto.subtle.encrypt(settings, key, plaintext));
assert.deepEqual(sealed, expected);
const opened = Buffer.from(await webcrypto.subtle.decrypt(settings, key, expected));
assert.deepEqual(opened, plaintext);
console.log(sealed.toString('hex'));
