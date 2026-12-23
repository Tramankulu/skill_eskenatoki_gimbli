"""Small regression tests for the reusable outline generator, run without Blender."""
import unittest
import numpy as np
from ink_module import feature_edges,foliage_rim,draw_stroke,resolve_linework
import random

def bucket(faces):
    v=[];f=[]
    for p in faces:
        f.append(tuple(range(len(v),len(v)+len(p))));v.extend(p)
    return {'stone':(v,f,[])}

class InkTests(unittest.TestCase):
    def test_crease_not_coplanar(self):
        a,b,c,d=(0,0,1),(1,0,1),(1,1,1),(0,1,1)
        e,f=(0,0,2),(1,0,2)
        edges,_=feature_edges(bucket([[a,b,c],[a,c,d],[a,e,f,b]]),min_length=.1)
        pairs={frozenset((x,y)) for _,x,y in edges}
        self.assertIn(frozenset((a,b)),pairs)
        self.assertNotIn(frozenset((a,c)),pairs)
        self.assertEqual(len(edges),1)
    def test_alpha_unchanged(self):
        p=np.ones((9,9,4),dtype=np.float32);p[:2,:,3]=0
        q=foliage_rim(p,1,.65)
        np.testing.assert_array_equal(q[:,:,3],p[:,:,3])
        self.assertLess(float(q[2,4,0]),1.0)
        self.assertEqual(float(q[5,4,0]),1.0)
    def test_stroke_quad_count(self):
        out=[]
        draw_stroke(lambda m,p:out.append(p),(0,0,1),(2,0,1),.01,random.Random(1),'ink')
        self.assertEqual(len(out),4)
        self.assertTrue(all(len(p)==4 for p in out))
    def test_bold_default(self):
        default=resolve_linework({})
        self.assertEqual(default['structure_radius_m'],.045)
        self.assertEqual(default['detail_radius_m'],.030)
        self.assertEqual(default['foliage_rim_px'],6)
        self.assertIsNone(resolve_linework({'linework':False}))
        self.assertEqual(resolve_linework({'linework':{'detail_radius_m':.009}})['detail_radius_m'],.009)
        self.assertEqual(resolve_linework({'linework':{'detail_radius_m':.009}})['structure_radius_m'],.045)
        with self.assertRaises(ValueError):resolve_linework({'linework':{'typo':1}})
    def test_budget(self):
        a,b,c,d=(0,0,1),(1,0,1),(1,1,1),(0,1,1)
        e,f,g,h=(0,0,2),(1,0,2),(1,1,2),(0,1,2)
        edges,_=feature_edges(bucket([[a,b,c,d],[e,h,g,f],[a,e,f,b],[b,f,g,c],[c,g,h,d],[d,h,e,a]]),max_edges=3)
        self.assertEqual(len(edges),3)
if __name__=='__main__':unittest.main()
