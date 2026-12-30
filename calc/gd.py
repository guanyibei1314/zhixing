from heat import *; import subprocess
m=Motor(**OURS); m.mesh(.003); NI=500.; T0=m.dq(NI); te=m._te[1]; ab=[-NI*sin(te-k*2*pi/3) for k in range(3)]
J=sum(ab[k]*m.jA[k] for k in range(3))/m.Ahalf*1e6
tag=np.where(m.reg==0,np.where(m.gap,5,4),m.reg); tag=tag.copy()
k=np.round((m.Ael-m.th)/(pi/m.p)).astype(int)%(2*m.p); mg=m.reg==2; tag[mg]=100+k[mg]
cu=m.reg==4; hs=2*m.slot+m.half; tag[cu]=200+hs[cu]
with open('m.msh','w') as f:
    f.write("$MeshFormat\n2.2 0 8\n$EndMeshFormat\n$Nodes\n%d\n"%len(m.xy)); [f.write("%d %.9g %.9g 0\n"%(i+1,x*1e-3,y*1e-3)) for i,(x,y) in enumerate(m.xy)]; f.write("$EndNodes\n$Elements\n%d\n"%(len(m.T)+len(m.bnd)+len(m.bni)))
    n=1
    for q in np.r_[m.bnd,m.bni]: f.write("%d 15 2 9 9 %d\n"%(n,q+1)); n+=1
    for t,g in zip(m.T,tag): f.write("%d 2 2 %d %d %d %d %d\n"%(n,g,g,*(t+1))); n+=1
    f.write("$EndElements\n")
hc=lambda i:(1 if i%2==0 else -1)*m.Br/mu0/m.mur
mags="\n".join(f" M[Region[{100+i}]] = Vector[{hc(i)*cos(m.th+i*pi/m.p)},{hc(i)*sin(m.th+i*pi/m.p)},0];" for i in range(2*m.p))
js="\n".join(f" js[Region[{200+i}]] = Vector[0,0,{J[cu&(hs==i)][0]}];" for i in range(2*m.Ns))
b=np.linspace(1e-3,3.2,400); nu,_=nu_iron(b**2); lst=f"0,{nu[0]:.8g},"+",".join(f"{x*x:.8g},{y:.8g}" for x,y in zip(b,nu))
open('m.pro','w').write(f"""Group {{ Mag=Region[{{100:{99+2*m.p}}}]; Cu=Region[{{200:{199+2*m.Ns}}}]; Fe=Region[{{1,3}}]; Gap=Region[5]; Air=Region[{{4,5}}]; Dir=Region[9]; Lin=Region[{{Air,Mag,Cu}}]; Dom=Region[{{Lin,Fe}}]; }}
Function {{ mu0=4e-7*Pi; nu[Region[{{Air,Cu}}]]=1/mu0; nu[Mag]=1/(mu0*{m.mur});
{mags}
{js}
 lst()={{{lst}}}; nub[]=InterpolationAkima[$1]{{lst()}}; dnub[]=dInterpolationAkima[$1]{{lst()}};
 nu[Fe]=nub[SquNorm[$1]]; dhdb[Fe]=2*dnub[SquNorm[$1]]*SquDyadicProduct[$1]; }}
Jacobian {{ {{Name V; Case{{ {{Region All; Jacobian Vol;}} }} }} }}
Integration {{ {{Name I; Case{{ {{Type Gauss; Case{{ {{GeoElement Triangle; NumberOfPoints 1;}} }} }} }} }} }}
Constraint {{ {{Name A; Case{{ {{Region Dir; Value 0;}} }} }} }}
FunctionSpace {{ {{Name H; Type Form1P; BasisFunction{{ {{Name s;NameOfCoef a;Function BF_PerpendicularEdge;Support Region[{{Dom,Dir}}];Entity NodesOf[All];}} }} Constraint{{ {{NameOfCoef a;EntityType NodesOf;NameOfConstraint A;}} }} }} }}
Formulation {{ {{Name F; Type FemEquation; Quantity{{ {{Name a;Type Local;NameOfSpace H;}} }} Equation{{
 Galerkin{{[nu[{{d a}}]*Dof{{d a}},{{d a}}];In Dom;Jacobian V;Integration I;}}
 Galerkin{{JacNL[dhdb[{{d a}}]*Dof{{d a}},{{d a}}];In Fe;Jacobian V;Integration I;}}
 Galerkin{{[-M[],{{d a}}];In Mag;Jacobian V;Integration I;}}
 Galerkin{{[-js[],{{a}}];In Cu;Jacobian V;Integration I;}} }} }} }}
Resolution {{ {{Name R; System{{ {{Name S;NameOfFormulation F;}} }} Operation{{ InitSolution[S]; IterativeLoop[60,1e-6,0.7]{{GenerateJac[S];SolveJac[S];}} SaveSolution[S]; }} }} }}
PostProcessing {{ {{Name P; NameOfFormulation F; Quantity{{ {{Name T; Value{{ Integral{{ [ (X[]*CompX[{{d a}}]+Y[]*CompY[{{d a}}])*(-Y[]*CompX[{{d a}}]+X[]*CompY[{{d a}}])/Sqrt[X[]^2+Y[]^2]/mu0/{(m.Rg[1]-m.Rg[0])*1e-3} ]; In Gap; Jacobian V; Integration I; }} }} }} }} }} }}
PostOperation {{ {{Name O; NameOfPostProcessing P; Operation{{ Print[T[Gap],OnGlobal,Format Table,File "T.txt"]; }} }} }}
""")
r=subprocess.run("getdp m.pro -msh m.msh -solve R -pos O -v 3",shell=True,capture_output=True,text=True); print((r.stdout+r.stderr)[-900:]); print('own FE',T0,'getdp',float(open('T.txt').read().split()[-1])*m.L*1e-3)
