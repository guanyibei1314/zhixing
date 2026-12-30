"""Closed dimension chains. Nominals are the measured faces (json from measure.py); tolerances carry their source. + opens the gap, - closes it.
WC = worst case, RSS = root sum of squares of the half-ranges about the shifted mean. Sources:
 ISO 492 P0 ring width 0/-0.120 (bore 10-50, lily-bearing.com table, secondary); RA/RA-C width 0/-0.120, bore 0/-0.012, OD 0/-0.013, C0 0..15 um (THK catalogue Table 13, secondary read)
 f / m = ISO 2768-1 fine / medium by size; PCB thickness +-10 % = fab practice; P = proposed here because the drawing gives none."""
import json,sys,math
f27=lambda L:.05 if L<=6 else .1 if L<=30 else .15
m27=lambda L:.1 if L<=6 else .2 if L<=30 else .3
RES=[]
def chain(name,terms,lo=None,hi=None,why='',dT=0.):
    nom=sum(s*v for s,v,*_ in terms); up=dn=0; mean=0; q=0
    for s,v,a,b,*_ in terms:
        A,B=(a,b) if s>0 else (-b,-a); up+=B; dn+=A; mean+=(A+B)/2; q+=((B-A)/2)**2
    wc=(nom+dn,nom+up); r=math.sqrt(q); rs=(nom+mean-r,nom+mean+r)
    ok=lambda iv:(lo is None or iv[0]>=lo-1e-6) and (hi is None or iv[1]<=hi+1e-6)
    v='PASS' if ok(wc) else 'RSS only' if ok(rs) else 'FAIL'
    RES.append(dict(name=name,nom=round(nom,3),wc=[round(x,3) for x in wc],rss=[round(x,3) for x in rs],limit=[lo,hi],why=why,res=v)); return wc
def run(m,verbose=True):
    RES.clear(); T=lambda v,t:(v,-t,t); L=lambda iv:iv[1]-iv[0]
    s=lambda sign,v,t,txt='':(sign,v,-t,t,txt)
    # 1 length: cover posts - board - bulkhead posts - rim - housing - front housing
    boarded=m['cover_wall_top']<m['rim'][0]-.05
    t=[s(1,m['cover_post_top']-m['cover_back'],.05,'cover post, f'),s(1,1.6,.16,'board, fab +-10 %'),s(1,m['rim'][0]-m['bulkhead_post'],.05,'bulkhead post, f')] if boarded else [s(1,m['cover_wall_top']-m['cover_back'],m27(10))]
    chain('总长 67',t+[s(1,L(m['rim']),f27(2.5),'rim, f'),s(1,m['housing_front']-m['housing_rear'],f27(28.6),'housing, f'),s(1,m['fh_front']-m['fh_rear'],f27(25.6),'front housing, f')],66.7,67.3,'ISO 2768-m 对 67：±0.3')
    # 2 board clamp: gap left at the cover wall when the posts clamp the board (must stay open)
    chain('板夹紧后侧壁缝',[s(1,m['cover_post_top'],.05),s(1,1.6,.16),s(1,m['rim'][0]-m['bulkhead_post'],.05),s(-1,m['cover_wall_top'],.05)],0,None,'<0 时侧壁先顶死，板夹不住')
    # 3 stator clamp vs rim: positive = gap at stack when rim is seated
    g=(m['stator'][1]-m['stator'][0]); far=m['bulkhead_clamp_end']-m['rim'][1]
    chain('铁心后端面到后隔板压环',[s(1,m['housing_stop']-m['housing_rear'],.05,'P: f-class +-0.05'),s(-1,g,.10,'stack +-0.1, P (lamination practice)'),s(-1,far,.05)],0.05,None,'后隔板只能坐在一个面上；要么全隙要么全压')
    # 4 outer ring clamp of RA5008: thickness the spacer has to have (ground at assembly)
    sp=[s(1,m['fh_lip'][0]-m['fh_rear'],.05,'depth, P f'),s(-1,m['spigot_end']-m['housing_front'],.05),s(-1,L(m['ring2']),.05),(-1,L(m['RA']),-.12,0.,'THK')]
    chain('隔环所需厚度',sp,None,1.5,'毛坯只有 1.4+0.1 磨量')
    # 5 room behind the outer ring: ring rear face must stand proud of the bore step
    chain('外圈后端面高出孔台阶',[s(1,m['fh_step'],.05,'step depth'),s(-1,m['fh_lip'][0],.05),(1,L(m['RA']),-.12,0.,'THK')],0.02,None,'<0 时隔环顶到台阶，压不住外圈')
    # 6 inner ring clamp: ring proud of the carrier seat
    chain('内圈高出压环座',[(1,L(m['RA']),-.12,0.,'THK'),s(-1,m['oc_seat']-m['oc_shoulder'][1],.05)],0.02,0.35,'<0 时压环压不到内圈')
    # 7 output face against housing face (positive = output proud)
    chain('输出面高出大腿面',[s(1,m['oc_face']-m['oc_shoulder'][1],.05),(-1,L(m['RA']),-.12,0.),s(-1,m['fh_front']-m['fh_lip'][0],.05)],0.0,None,'<0 时小腿件先擦到机壳前面')
    # 8 6706 float: floor to step minus width; output side located by RA5008
    chain('6706 轴向间隙',[s(1,m['sr_step'],0),s(-1,m['seat6706_floor'],.05,'floor depth from s41.4'),(-1,L(m['brg_c']),-.12,0.,'ISO 492'),s(1,0,.05,'front housing depth'),s(1,0,.05,'ring2/RA path'),(1,0,-.12,0,'RA width'),s(1,0,.05,'carrier shoulder to pin step'),s(1,0,.05,'pin body length'),s(1,0,.05,'support ring')],0.05,None,'<0 时两处轴承互顶')
    # 9 rotor bearings: collar to holder step minus rings and housing shoulder
    chain('转子轴向间隙（托架顶到位时）',[s(1,m['collar']-m['holder_step'],0,'set by gluing'),(-1,L(m['brg_a']),-.12,0.),(-1,L(m['brg_b']),-.12,0.),s(-1,L(m['bearing_shoulder']),.02,'P')],-.001,0.05,'托架按图定位则间隙随轴承宽度变')
    # 10 stage 1 planet float, 11 stage 2 planet float
    chain('一级行星轮端隙',[s(1,m['c1_pad']-m['pin1_cap_front'],.05,'pin press depth'),s(-1,L(m['planet1']),.03,'P')],0.1,0.5,'公开做法 0.1–0.5')
    chain('二级行星轮端隙',[s(1,m['oc_pad']-m['sr_pad'],.05,'fixture'),s(-1,L(m['planet2']),.03,'P')],0.1,0.6,'同上')
    # 12 carrier 1 stops
    r1=m['pin1'][0]-m['rotor_web'][1]; rear=m['c1_relief']-m['shaft'][1]; oc=m.get('oc_pad_center') or m['oc_shoulder'][0]
    first='转子轮毂对行星销帽' if r1<rear else '太阳轮端面'
    chain('销帽到轮毂的余量（设计止推先接触后）',[s(1,r1,.05),s(-1,rear,.05)],0.1,None,'必须先由设计的止推面接触；现在先碰：'+first)
    fr=min(m['sr_rear']-m['c1_disc_front'],oc-m['sun2'][1][1] if len(m['sun2'])>1 else 9)
    chain('一级行星架总轴向窜动',[s(1,min(rear,r1),.05),s(1,fr,.05),s(1,0,.05)],0.1,0.7,'两端止推之和')
    # 13 tooth overlap (worst axial positions)
    sun2=m['sun2'][1] if len(m['sun2'])>1 else m['sun2'][0]
    f2=(m['oc_pad']-m['sr_pad']-L(m['planet2']))/2; need=L(m['planet2']); ov=min(sun2[1]-min(rear,r1),m['planet2'][1]+f2)-max(sun2[0]-min(rear,r1),m['planet2'][0]+f2); ov2=min(sun2[1]+fr,m['planet2'][1]-f2)-max(sun2[0]+fr,m['planet2'][0]-f2)
    RES.append(dict(name='二级啮合最小重叠',nom=round(min(ov,ov2),3),wc=[round(min(ov,ov2)-.1,3)]*2,rss=[round(min(ov,ov2)-.05,3)]*2,limit=[need*.95,None],why='齿面强度按 11 算；低于 95% 要重算',res='PASS' if min(ov,ov2)-.1>=need*.95 else 'FAIL'))
    # 14 encoder gaps: disc set with a depth gauge from the bulkhead posts
    chain('输出编码气隙（磁片到芯片顶）',[s(1,m['disc'][0]-m['bulkhead_post'],.10,'depth-gauge set, P'),s(-1,m['out_chip_top']-m['board'][1],.10,'package 0.9 +-0.1'),s(1,0,.03,'RA5008 axial play, P')],1.6,2.4,'MA600A 样例 Ø5×2.5 N35 气隙 2.0；磁场 20–80 mT')
    chain('转子编码磁环离芯片顶',[s(1,m['ringmag'][0]-m['bulkhead_post'],.10),s(-1,m['rot_chip_top']-m['board'][1],.10)],-.5,None,'芯片在环外侧，不会相碰')
    # 15 thermal pad
    gap=[s(1,m['fet'][0],0),s(-1,m['fet_boss'],.05,'boss from post datum'),(1,0,0,.20,'package 0.55-0.75, Infineon outline via PCB agent'),(-1,0,0,.08,'solder')]
    lo,hi=chain('功率管到凸台间隙',gap,None,None,'见下行压缩率')
    free=1.016 if m['fet'][0]-m['fet_boss']>.55 else .5
    cmin=1-hi/(free*.9); cmax=1-lo/(free*1.1); RES.append(dict(name='导热垫压缩率 %',nom=round(100*(1-(m['fet'][0]-m['fet_boss'])/free)),wc=[round(100*cmin),round(100*cmax)],rss=['',''],limit=[10,60],why='自由厚 %.3f ±10%%'%free,res='PASS' if cmin>=.10 and cmax<=.6 else 'FAIL'))
    # 16 screws: engagement and distance from bottoming
    def screw(n,seat,length,top,bottom,d,tl=.42,mineng=1.):
        tip=seat+length if bottom>top else seat-length; eng=abs(tip-top); room=abs(bottom-tip)
        chain(n+' 旋合',[s(1,eng,0),s(1,0,tl,'length'),s(1,0,.1,'seat')],mineng*d,None,'%.1fd'%(eng/d)); chain(n+' 离孔底',[s(1,room,0),s(1,0,tl,'length'),s(1,0,.1),s(1,0,.1,'depth')],0,None,'')
    screw('前壳 M2.5×25',m['fh_cbore'],25,m['housing_front'],m['housing_stop'],2.5)
    for a,b in m['csk']:
        ln=b-a
        if ln>19: screw('定子 M2.5×%g'%ln,a,ln,m['housing_stop'],m['stator_tap_solid'][0][0],2.5)
        elif a<1: screw('后盖 M2.5×%g'%ln,a,ln,m['bulkhead_post'],m['cover_tap_solid'][0][0],2.5,.35)
        elif b>66: screw('压环 M2×%g'%ln,b,ln,m['oc_seat'],m['clamp_tap_solid'][-1][1],2,.24)
    e=[iv for iv in m['csk'] if 38<iv[1]<42 or 38<iv[1]<41.2]
    if e: chain('一级齿圈 M2.5×5 旋合',[s(1,2.4,.1),s(1,0,.24,'length tip past flange')],2.0,None,'钢对钢，法兰厚 2.4')
    # radial chains
    chain('磁钢绑带到定子气隙',[s(1,m['r_stator_bore'],.03,'bore Ø +-0.06, P'),s(-1,m['r_sleeve'],.05,'sleeve, P'),(1,0,-.0245,0,'stator h6 in H7'),(1,0,-.0245,0,'bulkhead h6 in H7'),(1,0,-.02,.0,'seat coaxial, P Ø0.04'),(1,0,-.009,0,'61803 radial play'),(1,0,-.025,0,'rotor runout 0.05 (build step)'),(1,0,-.03,0,'heat, 100 K rotor')],0.25,None,'单边 0.55，公开做法留一半以上')
    chain('转子轭到一级齿圈筒',[s(1,m['r_yoke_in'],.05),s(-1,m['r_ring1_out'],.05,'nitrided OD'),(1,0,-.025,0,'dowel holes Ø2 H7 position'),(1,0,-.0245,0),(1,0,-.02,0),(1,0,-.025,0)],0.15,None,'两件相对 5840 rpm')
    # hot fits of RA5008 (um on diameter): journal Al in steel ring, dT 45 K (housing limit 65 C)
    dT=45; k=(23.6-12.5)*1e-3
    for nm,j in (('h5',(-11,0)),('g5',(-20,-9)),('配磨 15–25',None)):
        jl,ju=j or (0,0); i=(jl+k*50*dT,ju+12+k*50*dT) if nm[1:]=='5' else (-25+k*50*dT,-15+k*50*dT); play=(0-.75*max(0,i[1]),15-.75*max(0,i[0]))
        RES.append(dict(name=f'RA5008 热态径向游隙 µm，轴颈 {nm}',nom=round(7.5-.75*max(0,(i[0]+i[1])/2),1),wc=[round(play[0],1),round(play[1],1)],rss=['',''],limit=[-8,None],why='C0 0..15；65 °C；内圈过盈的 75% 传到滚道；下限取 THK CC0 的 -8',res='PASS' if play[0]>=-8 else 'FAIL'))
    # axial clamp of the outer ring when hot: steel stack ring2+RA against aluminium depth
    g=(23.6-11.7)*1e-6*(L(m['ring2'])+L(m['RA']))*45*1e3
    RES.append(dict(name='外圈夹紧热损失 µm（+45 K）',nom=round(g,1),wc=[round(g,1)]*2,rss=['',''],limit=['',''],why='隔环冷态要高出至少这个量',res='→ 高出 0.02–0.04'))
    if verbose:
        for r in RES: print(f"{r['res']:8} {r['name']:24} 名义 {r['nom']}  WC {r['wc']}  RSS {r['rss']}  限 {r['limit']}  {r['why']}")
    return {r['name']:r for r in RES}
if __name__=='__main__':
    o=run(json.load(open(sys.argv[1]))); json.dump(o,open(sys.argv[2],'w'),ensure_ascii=False,indent=1)
