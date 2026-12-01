import unittest
from datetime import date
from unittest.mock import Mock
from import_data import normalize, key
from service import FoodSafetyService

# Artificial unit-test fixtures, NOT NYC data or application statistics.
class LogicTests(unittest.TestCase):
    def setUp(self):
        self.row={'camis':'123','dba':'Test only','inspection_date':'2024-01-01T00:00:00','inspection_type':'Cycle','score':'7','grade':'A','violation_code':'01','violation_description':'Test','critical_flag':'Critical'}
    def test_many_violations(self):
        other=dict(self.row,violation_code='02'); r,i,v,l,u=normalize([self.row,other]); self.assertEqual((len(r),len(i),len(v),len(l),u),(1,1,2,2,0))
    def test_duplicates(self):
        r,i,v,l,u=normalize([self.row,self.row]); self.assertEqual(list(l.values()),[2])
    def test_uninspected(self):
        r,i,v,l,u=normalize([dict(self.row,inspection_date='1900-01-01')]); self.assertEqual((len(r),len(i),u),(1,0,1))
    def test_no_violation(self):
        r,i,v,l,u=normalize([dict(self.row,violation_code=None)]); self.assertEqual((len(i),len(v),len(l)),(1,0,0))
    def test_distinct_inspections(self):
        r,i,v,l,u=normalize([self.row,dict(self.row,inspection_date='2024-01-02')]); self.assertEqual(len(i),2)
    def test_variant(self):
        r,i,v,l,u=normalize([self.row,dict(self.row,violation_description='Different')]); self.assertEqual(len(v),2)
    def test_validation(self):
        self.assertEqual(FoodSafetyService.validate(' note ',date.today(),'Open')[0],'note')
        for notes,due,status in [('',date.today(),'Open'),('x',None,'Open'),('x',date.today(),'Wrong'),('x'*1001,date.today(),'Open')]:
            with self.assertRaises(ValueError): FoodSafetyService.validate(notes,due,status)
    def test_parameterization(self):
        db=Mock(); service=FoodSafetyService(db); value="' OR 1=1 --"; service.search(value,'',''); sql,args=db.query.call_args.args; self.assertNotIn(value,sql); self.assertIn('%'+value+'%',args)
    def test_crud_parameterization(self):
        db=Mock(); s=FoodSafetyService(db); s.create('id','note',date.today(),'Open'); self.assertEqual(db.execute.call_args.args[1][0],'id'); s.update(1,'note',date.today(),'Closed'); self.assertEqual(db.execute.call_args.args[1][-1],1); s.delete(1); self.assertEqual(db.execute.call_args.args[1],(1,))
    def test_hash_stability(self): self.assertEqual(key('a',None),key('a',None)); self.assertNotEqual(key('a',None),key('a',''))
if __name__=='__main__': unittest.main()
