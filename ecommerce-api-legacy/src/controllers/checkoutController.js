'use strict';

const { APPROVED_CARD_PREFIX } = require('../config');
const courseModel = require('../models/courseModel');
const userModel = require('../models/userModel');

// Contrato do payload mantido por compatibilidade: usr, eml, pwd, c_id, card.
async function checkout(body) {
  const userName = body && body.usr;
  const email = body && body.eml;
  const password = body && body.pwd;
  const courseId = body && body.c_id;
  const cardNumber = body && body.card;

  if (!userName || !email || !courseId || !cardNumber) {
    return { status: 400, body: 'Bad Request' };
  }

  const course = await courseModel.findActiveById(courseId);
  if (!course) return { status: 404, body: 'Curso não encontrado' };

  // Gateway simulado: nunca logar número do cartão nem chave do gateway.
  const paymentStatus = String(cardNumber).startsWith(APPROVED_CARD_PREFIX)
    ? 'PAID'
    : 'DENIED';
  if (paymentStatus === 'DENIED') {
    return { status: 400, body: 'Pagamento recusado' };
  }

  const userId = await userModel.findOrCreate(userName, email, password);
  const enrollmentId = await courseModel.createEnrollment(userId, courseId);
  await courseModel.createPayment(enrollmentId, course.price, paymentStatus);
  await courseModel.audit(`Checkout curso ${courseId} por ${userId}`);

  return { status: 200, body: { msg: 'Sucesso', enrollment_id: enrollmentId } };
}

async function financialReport() {
  return { status: 200, body: await courseModel.financialReport() };
}

async function deleteUser(userId) {
  await userModel.deleteWithEnrollments(userId);
  return { status: 200, body: 'Usuário deletado com matrículas e pagamentos removidos.' };
}

module.exports = { checkout, financialReport, deleteUser };
