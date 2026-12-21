'use strict';

// Autenticação JWT (HS256) com crypto nativo. Segredo por ambiente
// (JWT_SECRET); token forjado ou expirado é rejeitado na verificação.
const crypto = require('crypto');
const { config } = require('../config');

const TOKEN_TTL_SECONDS = 3600;

function b64url(data) {
  return Buffer.from(data).toString('base64url');
}

function issueToken(user) {
  const now = Math.floor(Date.now() / 1000);
  const header = { alg: 'HS256', typ: 'JWT' };
  const payload = { sub: String(user.id), role: user.role || 'user', iat: now, exp: now + TOKEN_TTL_SECONDS };
  const signingInput = `${b64url(JSON.stringify(header))}.${b64url(JSON.stringify(payload))}`;
  const signature = crypto.createHmac('sha256', config.jwtSecret).update(signingInput).digest('base64url');
  return `${signingInput}.${signature}`;
}

function verifyToken(token) {
  try {
    const [headerB64, payloadB64, signatureB64] = String(token).split('.');
    const header = JSON.parse(Buffer.from(headerB64, 'base64url').toString());
    if (header.alg !== 'HS256') return null;
    const expected = crypto.createHmac('sha256', config.jwtSecret)
      .update(`${headerB64}.${payloadB64}`).digest();
    const given = Buffer.from(signatureB64, 'base64url');
    if (given.length !== expected.length || !crypto.timingSafeEqual(given, expected)) return null;
    const payload = JSON.parse(Buffer.from(payloadB64, 'base64url').toString());
    if (!payload.exp || payload.exp < Math.floor(Date.now() / 1000)) return null;
    return payload;
  } catch {
    return null;
  }
}

module.exports = { issueToken, verifyToken };
