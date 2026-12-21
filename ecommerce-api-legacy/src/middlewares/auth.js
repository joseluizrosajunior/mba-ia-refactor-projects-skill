'use strict';

const { verifyToken } = require('../services/auth');

function claimsFromRequest(req) {
  const header = req.headers.authorization || '';
  if (!header.startsWith('Bearer ')) return null;
  return verifyToken(header.slice('Bearer '.length).trim());
}

function requireAuth(req, res, next) {
  const claims = claimsFromRequest(req);
  if (!claims) return res.status(401).json({ error: 'Autenticação necessária' });
  req.user = claims;
  return next();
}

function requireRole(...roles) {
  return (req, res, next) => {
    const claims = claimsFromRequest(req);
    if (!claims) return res.status(401).json({ error: 'Autenticação necessária' });
    if (!roles.includes(claims.role)) return res.status(403).json({ error: 'Acesso negado' });
    req.user = claims;
    return next();
  };
}

module.exports = { requireAuth, requireRole };
