'use strict';

const { run, get, all } = require('./database');

async function findActiveById(courseId) {
  return get('SELECT * FROM courses WHERE id = ? AND active = 1', [courseId]);
}

async function createEnrollment(userId, courseId) {
  const { lastID } = await run(
    'INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)',
    [userId, courseId]
  );
  return lastID;
}

async function createPayment(enrollmentId, amount, status) {
  const { lastID } = await run(
    'INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)',
    [enrollmentId, amount, status]
  );
  return lastID;
}

async function audit(action) {
  await run("INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))", [action]);
}

async function financialReport() {
  // Uma única query com JOINs (sem N+1), agrupando em memória.
  const rows = await all(
    `SELECT c.id AS course_id, c.title AS course,
            u.name AS student, p.amount AS paid, p.status AS payment_status
     FROM courses c
     LEFT JOIN enrollments e ON e.course_id = c.id
     LEFT JOIN users u ON u.id = e.user_id
     LEFT JOIN payments p ON p.enrollment_id = e.id
     ORDER BY c.id`
  );

  const report = [];
  const byCourse = new Map();
  for (const row of rows) {
    let courseData = byCourse.get(row.course_id);
    if (!courseData) {
      courseData = { course: row.course, revenue: 0, students: [] };
      byCourse.set(row.course_id, courseData);
      report.push(courseData);
    }
    if (row.student !== null || row.paid !== null) {
      if (row.payment_status === 'PAID') courseData.revenue += row.paid;
      courseData.students.push({
        student: row.student || 'Unknown',
        paid: row.paid || 0,
      });
    }
  }
  return report;
}

module.exports = {
  findActiveById,
  createEnrollment,
  createPayment,
  audit,
  financialReport,
};
