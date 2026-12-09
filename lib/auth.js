// Checks Firebase sign-in tokens (ID tokens) without any Google service account:
// the token is a JWT signed by Google, so we check its signature against Google's published
// certificates and check it was issued for this Firebase project and hasn't expired.
const crypto = require('crypto');
const CFG = require('../firebase-config.js');
const CERTS_URL = 'https://www.googleapis.com/robot/v1/metadata/x509/securetoken@system.gserviceaccount.com';
let certs = null, certsUntil = 0;

async function getCerts() {
  if (certs && Date.now() < certsUntil) return certs;
  const r = await fetch(CERTS_URL);
  if (!r.ok) throw new Error('certs ' + r.status);
  const m = /max-age=(\d+)/.exec(r.headers.get('cache-control') || '');
  certs = await r.json();
  certsUntil = Date.now() + (m ? +m[1] * 1000 : 3600e3);
  return certs;
}
const b64 = s => Buffer.from(s.replace(/-/g, '+').replace(/_/g, '/'), 'base64');

// -> { uid, anon, email } or null
async function verify(token) {
  if (typeof token !== 'string' || token.length > 4096) return null;
  // local testing only: the dev server sets ACCOUNT_FAKE, the real site never does
  if (process.env.ACCOUNT_FAKE === '1' && token.startsWith('fake:')) {
    const [, uid, kind] = token.split(':');
    return /^[A-Za-z0-9]{4,40}$/.test(uid) ? { uid, anon: kind === 'anon', email: kind === 'anon' ? '' : uid + '@test' } : null;
  }
  const pid = CFG.projectId;
  if (!pid) return null;
  const parts = token.split('.');
  if (parts.length !== 3) return null;
  try {
    const head = JSON.parse(b64(parts[0]).toString()), body = JSON.parse(b64(parts[1]).toString());
    if (head.alg !== 'RS256' || !head.kid) return null;
    const pem = (await getCerts())[head.kid];
    if (!pem) return null;
    const ok = crypto.verify('RSA-SHA256', Buffer.from(parts[0] + '.' + parts[1]), crypto.createPublicKey(pem), b64(parts[2]));
    if (!ok) return null;
    const now = Date.now() / 1000;
    if (body.aud !== pid || body.iss !== 'https://securetoken.google.com/' + pid) return null;
    if (!(body.exp > now) || !(body.iat < now + 300) || typeof body.sub !== 'string' || !body.sub || body.sub.length > 128) return null;
    return { uid: body.sub, anon: !!(body.firebase && body.firebase.sign_in_provider === 'anonymous'), email: body.email || '' };
  } catch { return null; }
}
module.exports = { verify };
