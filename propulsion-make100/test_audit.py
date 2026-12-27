# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import audit_v9 as a
def test_intensity_peak(): assert abs(a.intensity(10,10)-1)<1e-9
def test_taper_paid(): 
    b,c=a.family_b(); assert c['B5']
def test_hex_inf(): 
    r,_=a.retained(12,float('inf'),[1,2,3]); assert r==1.0
def test_forged_zero():
    _,_,f,_=a.family_a([2026138701]); assert f==0.0
if __name__=='__main__':
    for n,f in list(globals().items()):
        if n.startswith('test_'): f(); print(n,'ok')
