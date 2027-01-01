from unittest import TestCase

import numpy as np

from vibeweights.retention11lm import Guard


class GuardTests(TestCase):
    def setUp(self):
        self.x = np.eye(2,dtype='i2')
        self.a = np.array([[10,10],[0,0],[0,0]])
        self.b = np.array([[0,0],[30,11],[0,0]])
        self.c = np.array([[0,0],[0,0],[13,13]])
        self.g = Guard(self.b)

    def scores(self):
        return self.g.predict(self.x,self.a,self.c)

    def test_stronger_alternative_then_joint_priority(self):
        votes = self.scores()
        self.assertEqual(len(votes),13)
        self.assertEqual(votes['keepLearn'].tolist(),[1,1])
        self.assertEqual(votes['joint'].tolist(),[2,2])
        self.assertEqual(votes['keepGlobal'].tolist(),[0,0])

    def test_unlabeled_predictions_cannot_teach(self):
        before = self.scores()
        before['takeLearn'][:] = 0
        self.b[:] = 0
        self.assertEqual(self.scores()['takeLearn'].tolist(),[2,2])
        self.assertEqual(self.scores()['keepLearn'].tolist(),[1,1])

    def test_groups_disagree_and_unrelated_class_does_not_count(self):
        self.g.teach(0,self.x,self.a,self.c,np.array([0,1]))
        votes = self.scores()
        self.assertEqual(votes['keepLearn'].tolist(),[0,1])
        self.assertEqual(votes['keepGlobal'].tolist(),[0,0])
        self.assertEqual(votes['takeLearn'].tolist(),[0,0])
        self.assertEqual(votes['joint'].tolist(),[0,1])

    def test_price_four_treats_losses_differently(self):
        examples = self.x[[0,0,0]]
        self.g.teach(0,examples,self.a,self.c,np.array([1,1,0]))
        self.assertEqual(self.scores()['keepLearn'].tolist(),[1,1])
        self.assertEqual(self.scores()['keepSafe'].tolist(),[0,0])

    def test_errors_leave_the_lesson_open(self):
        for labels in ([0], [1,3], [-1,0], [0.,1.]):
            with self.assertRaises(ValueError):
                self.g.teach(0,self.x,self.a,self.c,np.array(labels))
        self.g.teach(0,self.x,self.a,self.c,np.array([1,1]))
        for step in (0,2,True):
            with self.assertRaises(ValueError):
                self.g.teach(step,self.x,self.a,self.c,np.array([0,0]))
        self.assertEqual(self.scores()['keepGlobal'].tolist(),[1,1])

    def test_invalid_space_and_ranges(self):
        for x in (self.x*1025,-self.x,self.x*0,self.x[:,0:1],self.x[:0],self.x.astype(float)):
            with self.assertRaises(ValueError):
                self.g.predict(x,self.a,self.c)
        for w in (self.a[:2],self.c*9000,self.a.astype(float)):
            with self.assertRaises(ValueError):
                self.g.predict(self.x,self.a,w)

    def test_permutation_and_tied_scores(self):
        self.g.teach(0,self.x,self.a,self.c,np.array([0,1]))
        h = Guard(self.b)
        h.teach(0,self.x[::-1],self.a,self.c,np.array([1,0]))
        for name,value in h.predict(self.x,self.a,self.c).items():
            np.testing.assert_array_equal(value,self.scores()[name])
        tied = np.zeros_like(self.a)
        self.assertEqual(Guard(tied).predict(self.x,tied,tied)['joint'].tolist(),[0,0])

    def test_absence_of_later_feedback_is_not_a_negative(self):
        self.g.teach(0,self.x,self.a,self.c,np.array([1,1]))
        for i in range(1,11):
            self.g.teach(i,self.x,self.a,self.c,np.array([2,2]))
        self.assertEqual(self.scores()['keepLearn'].tolist(),[1,1])
