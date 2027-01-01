"""Contratos de proyección, visibilidad y comparación temporal."""
import unittest
from unittest.mock import patch

import numpy as np
from medir import unproject, project, samples, sweep, strip_measurement, shadow_control


class TrackingTests(unittest.TestCase):
    def test_pixel_centres_and_top_left_origin(self):
        # Matriz asimétrica con división por w y traslación.
        vp = np.array([[2., 0, 0, .13], [0, 1.1, 0, -.07], [0, 0, -1.0003, -.300045], [0, 0, -1., 0]])
        xy = np.array([[0, 0], [1079, 623], [540, 311]])
        depth = np.array([.3, .9, .87])
        xyz = unproject(xy, depth, vp)
        self.assertGreater(xyz[0, 1], xyz[1, 1])
        projected, recovered = project(xyz, vp)
        np.testing.assert_allclose(projected, xy+.5, atol=1e-8)
        np.testing.assert_allclose(recovered, depth, atol=1e-9)

    def test_outside_occluded_other_surface_and_repeated_pixel(self):
        pixels = np.array([[.2,.3], [.4,.8], [-.3,.7], [1.5,.5], [.5,1.5], [2.,1.1]])
        observed = np.array([[.8,.3],[.8,.8]])
        face = np.array([[True,True],[False,True]])
        coords, valid, error = samples(pixels, np.full(len(pixels),.8), observed, face, 1100)
        self.assertEqual(valid.tolist(), [True,True,False,False,False,False])
        self.assertEqual(len(np.unique(coords[valid],axis=0)), 1)
        self.assertGreater(error[3], .1)
        self.assertEqual(error[0], 0.)

    def test_reversal_and_largest_step_are_different_checks(self):
        series = [29., 30., 26., 30., 29.]
        s = sweep(series)
        self.assertEqual(s['maxStep'], 4.)
        self.assertEqual(s['stepFrames'], [1,2])
        self.assertEqual(s['maxReturnDelta'], 0.)
        self.assertEqual(sweep([29., 30., 26., 31., 28.])['maxReturnDelta'], 1.)

    def test_pixel_footprint_scales_with_camera_depth(self):
        expected = np.array([.90, .83])
        z = 150 / (1000 - 999.85*expected)
        measured = (1000 - 150/(z + .002)) / 999.85
        coords = np.array([[.5,.5],[1.5,.5]])
        _, valid, error = samples(coords, expected, measured[None,:], np.ones((1,2),bool), 1100.)
        self.assertEqual(valid.tolist(), [True,False])
        np.testing.assert_allclose(error, [.002,.002])

    def test_opposing_changes_cannot_hide_in_mean_lift(self):
        on = np.array([[[10,10,10],[20,20,20]]], dtype=np.uint8)
        off = on[:,::-1]
        accepted = np.array([True,True])
        track = np.array([[0,0],[1,0]]), accepted, np.zeros(2)
        result, effect = strip_measurement(on,off,track,accepted)
        self.assertAlmostEqual(result['lift'],0)
        self.assertEqual(result['changedAnchors'],2)
        np.testing.assert_allclose(effect,[10,-10])

    def test_two_anchors_can_share_one_changed_pixel(self):
        on = np.zeros((1,1,3), dtype=np.uint8)
        accepted = np.array([True, True])
        track = np.zeros((2,2), dtype=int), accepted, np.zeros(2)
        result, _ = strip_measurement(on,on+1,track,accepted)
        self.assertEqual(result['changedAnchors'], 2)
        self.assertEqual(result['changedPixels'], 1)
        self.assertEqual(result['unique'], 1)

    def test_shadow_changes_are_counted_separately_from_contact(self):
        depth = np.full((1024,1024),.75)
        depth[500,500] = .8
        altered = depth.copy()
        altered[0,0] = altered[500,500] = altered[512,512] = .6
        first = dict(index=0,light=dict(shadowVP=np.eye(4).ravel().tolist()), shadowUpdates=1,shadow='a')
        second = dict(index=1, shadowUpdates=1, shadow='b')
        anchors = dict(edge=np.array([[0.,0.,0.]]))
        with patch('medir.read_depth', side_effect=[(depth,None),(altered,None)]):
            stats = shadow_control(None, [first,second], anchors)
        self.assertEqual(len(stats['taps']),9)
        self.assertEqual(stats['updatesVsFirst'][1], dict(index=1, whole=3, street=2, neck=1))
        with patch('medir.read_depth',return_value=(depth,None)):
            with self.assertRaises(AssertionError):
                shadow_control(None,[first,dict(second,shadowUpdates=0)],anchors)


if __name__ == '__main__':
    unittest.main()
