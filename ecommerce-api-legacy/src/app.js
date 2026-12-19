'use strict';

// Entry point (composition root) da LMS API.
const express = require('express');
const { config } = require('./config');
const { initDb } = require('./models/database');
const routes = require('./views/routes');
const { errorHandler } = require('./middlewares/errorHandler');

const app = express();
app.use(express.json());
app.use(routes);
app.use(errorHandler);

initDb()
  .then(() => {
    app.listen(config.port, () => {
      console.log(`LMS API rodando na porta ${config.port}...`);
    });
  })
  .catch((err) => {
    console.error('Erro ao inicializar o banco:', err);
    process.exit(1);
  });
