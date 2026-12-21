'use strict';

const { run, get } = require('./database');
const { hashPassword } = require('../services/password');

async function findByEmail(email) {
  return get('SELECT id, name, email, role FROM users WHERE email = ?', [email]);
}

async function create(name, email, password) {
  const { lastID } = await run('INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', [
    name,
    email,
    hashPassword(password || '123456'),
  ]);
  return lastID;
}

async function findOrCreate(name, email, password) {
  const existing = await findByEmail(email);
  if (existing) return existing.id;
  return create(name, email, password);
}

async function deleteWithEnrollments(userId) {
  // Deleção consistente: pagamentos e matrículas do usuário saem junto.
  await run(
    'DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)',
    [userId]
  );
  await run('DELETE FROM enrollments WHERE user_id = ?', [userId]);
  const { changes } = await run('DELETE FROM users WHERE id = ?', [userId]);
  return changes;
}

async function findForLogin(email) {
  return get('SELECT id, name, email, pass, role FROM users WHERE email = ?', [email]);
}

module.exports = { findByEmail, findForLogin, create, findOrCreate, deleteWithEnrollments };
