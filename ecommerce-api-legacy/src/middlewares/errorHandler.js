'use strict';

// Error handler centralizado: detalhe vai para o log, cliente recebe
// resposta padronizada sem detalhes internos.
// eslint-disable-next-line no-unused-vars
function errorHandler(err, req, res, next) {
  console.error(err);
  res.status(500).send('Erro interno');
}

module.exports = { errorHandler };
