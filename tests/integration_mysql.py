"""Run after the genuine import: python -m tests.integration_mysql. Rolls back test changes."""
from db import Database

def main():
    db=Database(); rows=db.query('SELECT inspection_id FROM inspections LIMIT 1')
    assert rows, 'Import real data first'
    iid=rows[0]['inspection_id']; before=db.query('SELECT COUNT(*) AS n FROM follow_ups')[0]['n']
    class ExpectedRollback(Exception): pass
    try:
        with db.transaction() as cur:
            cur.execute("INSERT INTO follow_ups(inspection_id,notes,due_date) VALUES (%s,%s,CURRENT_DATE)",(iid,'Integration test rollback'))
            fid=cur.lastrowid
            cur.execute('SELECT status FROM follow_ups WHERE follow_up_id=%s',(fid,)); assert cur.fetchone()['status']=='Open'
            cur.execute("UPDATE follow_ups SET status='Closed' WHERE follow_up_id=%s",(fid,)); assert cur.rowcount==1
            cur.execute('DELETE FROM follow_ups WHERE follow_up_id=%s',(fid,)); assert cur.rowcount==1
            cur.execute("INSERT INTO follow_ups(inspection_id,notes,due_date) VALUES (%s,%s,CURRENT_DATE)",(iid,'Rollback verification'))
            raise ExpectedRollback()
    except ExpectedRollback: pass
    assert db.query('SELECT COUNT(*) AS n FROM follow_ups')[0]['n']==before
    print('MySQL CRUD and rollback checks passed.')
if __name__=='__main__': main()
