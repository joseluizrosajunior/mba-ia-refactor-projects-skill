'use strict';

// Configuração por variáveis de ambiente. Nenhum segredo no código.
const config = {
  port: Number(process.env.PORT) || 3000,
  dbPath: process.env.DB_PATH || ':memory:',
  paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || '',
  smtpUser: process.env.SMTP_USER || '',
  jwtSecret: process.env.JWT_SECRET || 'dev-only-change-me',
};

// Regra de aprovação do gateway simulado: cartão iniciado por 4 é aprovado.
const APPROVED_CARD_PREFIX = '4';

module.exports = { config, APPROVED_CARD_PREFIX };
