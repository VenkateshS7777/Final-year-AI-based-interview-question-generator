const router = require('express').Router();
const ctrl = require('../controllers/aiController');
const auth = require('../middleware/auth');

router.use(auth);

// Document-scoped AI features
router.get('/:id/summary', ctrl.summary);
router.get('/:id/mcqs', ctrl.mcqs);
router.get('/:id/flashcards', ctrl.flashcards);
router.post('/:id/chat', ctrl.chat);
router.get('/:id/exam-importance', ctrl.examImportance);
router.get('/:id/last-night', ctrl.lastNight);

// Study Planner — note these come AFTER document routes but use distinct paths
router.post('/study-plan', ctrl.createStudyPlan);
router.get('/study-plans', ctrl.listStudyPlans);
router.get('/study-plans/:id', ctrl.getStudyPlan);
router.patch('/study-plans/:id/progress', ctrl.updateStudyPlanProgress);
router.delete('/study-plans/:id', ctrl.deleteStudyPlan);

module.exports = router;
