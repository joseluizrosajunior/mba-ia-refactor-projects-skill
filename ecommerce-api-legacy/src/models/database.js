'use strict';

const sqlite3 = require('sqlite3').verbose();
const { config } = require('../config');
const { hashPassword } = require('../services/password');

const db = new sqlite3.Database(config.dbPath);

function run(sql, params = []) {
  return new Promise((resolve, reject) => {
    db.run(sql, params, function onRun(err) {
      if (err) reject(err);
      else resolve({ lastID: this.lastID, changes: this.changes });
    });
  });
}

function get(sql, params = []) {
  return new Promise((resolve, reject) => {
    db.get(sql, params, (err, row) => (err ? reject(err) : resolve(row)));
  });
}

function all(sql, params = []) {
  return new Promise((resolve, reject) => {
    db.all(sql, params, (err, rows) => (err ? reject(err) : resolve(rows)));
  });
}

async function initDb() {
  await run('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, pass TEXT, role TEXT DEFAULT \'user\')');
  const cols = await all('PRAGMA table_info(users)');
  if (!cols.some((c) => c.name === 'role')) {
    await run("ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'user'");
  }
  await run('CREATE TABLE IF NOT EXISTS courses (id INTEGER PRIMARY KEY, title TEXT, price REAL, active INTEGER)');
  await run('CREATE TABLE IF NOT EXISTS enrollments (id INTEGER PRIMARY KEY, user_id INTEGER, course_id INTEGER)');
  await run('CREATE TABLE IF NOT EXISTS payments (id INTEGER PRIMARY KEY, enrollment_id INTEGER, amount REAL, status TEXT)');
  await run('CREATE TABLE IF NOT EXISTS audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME)');

  const existing = await get('SELECT COUNT(*) AS total FROM courses');
  if (existing.total === 0) {
    // Dados de demonstração do projeto original; senha gravada com hash.
    await run('INSERT INTO users (name, email, pass, role) VALUES (?, ?, ?, ?)', [
      'Leonan',
      'leonan@fullcycle.com.br',
      hashPassword('123'),
      'admin',
    ]);
    await run(
      "INSERT INTO courses (title, price, active) VALUES ('Clean Architecture', 997.00, 1), ('Docker', 497.00, 1)"
    );
    await run('INSERT INTO enrollments (user_id, course_id) VALUES (1, 1)');
    await run("INSERT INTO payments (enrollment_id, amount, status) VALUES (1, 997.00, 'PAID')");
  }
}

module.exports = { db, run, get, all, initDb };
