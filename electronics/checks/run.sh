# run.sh BOARD PRO FABDIR
for c in c06_marks c07_edge c09_decoupling c10_hardware c11_leftover c12_emc; do timeout 200 python3 $c.py $1 2>/dev/null; done
python3 c13_rules.py $2; timeout 280 python3 c05_dfm.py $3 2>/dev/null
