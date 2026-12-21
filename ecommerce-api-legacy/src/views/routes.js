'use strict';

// Views/routes: só tradução HTTP. Nenhuma regra de negócio ou SQL aqui.
const express = require('express');
const checkoutController = require('../controllers/checkoutController');
const { requireRole } = require('../middlewares/auth');

const router = express.Router();

function handler(controllerFn) {
  return async (req, res, next) => {
    try {
      const { status, body } = await controllerFn(req);
      if (typeof body === 'string') res.status(status).send(body);
      else res.status(status).json(body);
    } catch (err) {
      next(err);
    }
  };
}

router.post('/api/checkout', handler((req) => checkoutController.checkout(req.body)));
router.post('/api/login', handler((req) => checkoutController.login(req.body)));
router.get('/api/admin/financial-report', requireRole('admin'), handler(() => checkoutController.financialReport()));
router.delete('/api/users/:id', requireRole('admin'), handler((req) => checkoutController.deleteUser(req.params.id)));

module.exports = router;
