from datetime import date

class FoodSafetyService:
    def __init__(self, db): self.db=db

    def search(self, text='', borough='', grade=''):
        return self.db.query('''SELECT r.camis,r.name,r.borough,r.cuisine,COUNT(i.inspection_id) AS inspections
          FROM restaurants r LEFT JOIN inspections i ON r.camis=i.camis
          WHERE (COALESCE(r.name,'') LIKE %s OR CAST(r.camis AS CHAR) LIKE %s) AND (%s='' OR r.borough=%s)
          AND (%s='' OR EXISTS (SELECT 1 FROM inspections x WHERE x.camis=r.camis AND x.grade=%s))
          GROUP BY r.camis,r.name,r.borough,r.cuisine ORDER BY r.name,r.camis LIMIT 500''',('%'+text+'%','%'+text+'%',borough,borough,grade,grade))

    def history(self,camis):
        return self.db.query('''SELECT inspection_id,inspection_date,inspection_type,action,grade,score FROM inspections WHERE camis=%s ORDER BY inspection_date DESC,inspection_id''',(camis,))

    def citations(self,camis):
        return self.db.query('''SELECT i.inspection_date,v.code,v.description,v.critical_flag,iv.source_row_count FROM inspections i JOIN inspection_violations iv USING(inspection_id) JOIN violations v USING(violation_id) WHERE i.camis=%s ORDER BY i.inspection_date DESC,v.code''',(camis,))

    @staticmethod
    def validate(notes,due,status):
        if not isinstance(notes,str) or not 1<=len(notes.strip())<=1000: raise ValueError('Notes must contain 1–1000 characters.')
        if not isinstance(due,date): raise ValueError('Select a due date.')
        if status not in ('Open','In progress','Closed'): raise ValueError('Invalid status.')
        return notes.strip(),due,status

    def create(self,iid,notes,due,status):
        return self.db.execute('INSERT INTO follow_ups(inspection_id,notes,due_date,status) VALUES (%s,%s,%s,%s)',(iid,*self.validate(notes,due,status)))
    def update(self,fid,notes,due,status):
        return self.db.execute('UPDATE follow_ups SET notes=%s,due_date=%s,status=%s WHERE follow_up_id=%s',(*self.validate(notes,due,status),fid))
    def delete(self,fid):
        return self.db.execute('DELETE FROM follow_ups WHERE follow_up_id=%s',(fid,))
    def followups(self):
        return self.db.query('''SELECT f.follow_up_id,f.inspection_id,r.name,i.inspection_date,f.notes,f.due_date,f.status FROM follow_ups f JOIN inspections i USING(inspection_id) JOIN restaurants r USING(camis) ORDER BY f.due_date,f.follow_up_id''')
