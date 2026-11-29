const router = require('express').Router();
const ctrl = require('../controllers/quizController');
const auth = require('../middleware/auth');

router.use(auth);
router.post('/submit', ctrl.submit);
router.get('/history', ctrl.history);
router.get('/stats', ctrl.stats);
router.get('/attempts/:id', ctrl.attempt);

module.exports = router;
