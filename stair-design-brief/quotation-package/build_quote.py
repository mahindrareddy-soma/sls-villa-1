from pathlib import Path
from math import hypot, atan, degrees
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.pagesizes import A3, landscape
from reportlab.platypus import Table, TableStyle, Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
ROOT=Path('/Users/mahindrasoma/Documents/ChatGPT/Villa 3D Model')
OUT=ROOT/'output/pdf/Villa-Stair-RFQ-Q01.pdf'
W,H=landscape(A3); c=canvas.Canvas(str(OUT),pagesize=(W,H))
c.setTitle('Villa stair RFQ Q01 - quotation only');c.setAuthor('Villa owner / concept coordination')
navy='#193047';teal='#087f8c';orange='#b75b24';grey='#e8eef2'
style=ParagraphStyle('cell',fontName='Helvetica',fontSize=9,leading=12,textColor=colors.HexColor(navy))
def txt(x,y,t,size=11,color=navy,bold=False):
 c.setFillColor(colors.HexColor(color));c.setFont('Helvetica-Bold' if bold else 'Helvetica',size)
 for i,l in enumerate(t.split('\n')):c.drawString(x,y-i*size*1.35,l)
def para(x,y,t,width,size=11):
 st=ParagraphStyle('p',parent=style,fontSize=size,leading=size*1.35)
 p=Paragraph(t,st);_,hh=p.wrap(width,1000);p.drawOn(c,x,y-hh);return hh
num=0
def page(title,sub):
 global num
 num+=1;c.setFillColor(colors.white);c.rect(0,0,W,H,fill=1,stroke=0)
 txt(35,H-40,'VILLA / FLOATING STEEL STAIR',12,teal,True)
 txt(35,H-73,title,24,bold=True);txt(35,H-97,sub,11)
 c.setStrokeColor(colors.HexColor(teal));c.line(35,H-110,W-35,H-110)
 txt(35,33,'Q01 | 13 SEP 2026 | MOKILA, HYDERABAD | mm unless noted | DO NOT SCALE',9)
 txt(35,18,'QUOTATION ONLY - provisional pricing sections, not a structural design or cutting / drilling instruction.',9,orange,True)
 txt(W-130,25,f'SHEET {num:02d} / 08',10,bold=True)
def end():c.showPage()
def box(x,y,w,h,fill=grey,stroke=navy):
 c.setLineWidth(1);c.setFillColor(colors.HexColor(fill));c.setStrokeColor(colors.HexColor(stroke));c.rect(x,y,w,h,fill=1,stroke=1)
def line(x,y,X,Y,col=navy,width=1):
 c.setStrokeColor(colors.HexColor(col));c.setLineWidth(width);c.line(x,y,X,Y)
def table(x,y,rows,widths,fs=9):
 st=ParagraphStyle('t',parent=style,fontSize=fs,leading=fs*1.3)
 data=[[Paragraph(str(a),st) for a in row] for row in rows]
 t=Table(data,colWidths=widths,hAlign='LEFT')
 t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#d8e9ee')),('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#b6c5cf')),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
 _,h=t.wrap(1100,1000);t.drawOn(c,x,y-h);return h
# 1
page('Selected design / request for budget quotation','Owner-selected layout finalized as the quotation basis. Site fit and structural sizing remain to be resolved.')
para(40,707,'<b>Scope:</b> Ground-to-first-floor U-shaped steel stair with floating appearance, two structural MS posts, guest-side anchoring A1 and first-floor beam anchoring A2. Upper concrete stairs remain independently supported and unchanged.',440,12)
table(40,616,[['Geometry / selected feature','Quotation basis'],['Floor rise','3270; 20 equal risers x 163.5'],['Walking sequence','6 lower treads; L1; one tread; L2; 10 upper treads; first floor'],['Treads / platforms','280 going; 1000 main-flight width; each landing 914.4 E-W x 1000 N-S'],['Direction / position','Westward first ascent; clockwise turn; landing west edge X=7375'],['Ground approach','First tread X=4780.6; 230.6 beyond guest doorway west edge'],['Main supports','C1 under tread 3/4; C2 under L2; A1 guest-side RC; A2 upper RC beam']],[170,270],10)
para(40,260,'<b>What is fixed for quoting:</b> appearance, sequence, dimensions above and two-post support intent. <b>What is not final:</b> member adequacy, connections, site dimensions, actual clear widths, support-beam capacity and the unresolved 28/78 mm north-south discrepancy. Price these as engineering / coordination items. Do not fabricate from Q01.',440,11)
c.drawImage(str(ROOT/'stair-design-brief/20-riser-aligned-landing/01-support-diagram.png'),520,250,width=620,height=465,preserveAspectRatio=True,mask='auto')
para(520,214,'<b>Steel sizes in this pack are explicit comparison allowances.</b> They are selected to obtain comparable budget quotes; they are not calculated minimums, safe working capacities or engineer-approved sections. Quote your engineered alternative separately, with revised mass and dimensions.',610,12)
para(40,125,'<b>Local review:</b> Mokila, Hyderabad, Telangana. Architect to establish the applicable building approval requirements. Traditional Vastu review retains westward, clockwise ascent in the same stair zone; it is not scientific validation or universal certification.',1080,10)
end()
#2
page('Dimensioned plan / selected alignment','The orange line is the owner-selected landing alignment. Do not reinterpret it as a surveyed structural section.')
c.drawImage(str(ROOT/'stair-design-brief/20-riser-aligned-landing/02-position-and-fit.png'),160,65,width=866.67,height=650,preserveAspectRatio=True,mask='auto')
end()
#3 sections
page('Flight sections / turn levels','Finished walking levels are controlling. Steel offsets, nosings and finish thickness must be coordinated beneath them.')
def steps(x,y,run_n,h0,start_r,scale=.19,landing_before=False):
 # x increases in direction of ascent; height drawn relative to start landing / ground.
 if landing_before:line(x-95,y,x,y,teal,3)
 px=x;py=y
 for i in range(run_n):
  h=(i+1)*163.5
  line(x+i*280*scale,y+i*163.5*scale,x+i*280*scale,y+h*scale,navy,1.5)
  line(x+i*280*scale,y+h*scale,x+(i+1)*280*scale,y+h*scale,navy,2)
  txt(x+(i+.4)*280*scale,y+h*scale+7,str(start_r+i),8)
 endx=x+run_n*280*scale;endy=y+(run_n+1)*163.5*scale
 line(endx,y+run_n*163.5*scale,endx,endy,navy,1.5);line(endx,endy,endx+90,endy,teal,3)
 return endx,endy
# lower
box(40,388,525,330,'#f5f8fa','#c3d0d9');txt(55,694,'A-A / LOWER FLIGHT: EAST TO WEST',13,teal,True)
ex,ey=steps(83,445,6,0,1,.14)
txt(70,416,'GF +0',10);txt(ex+8,ey+17,'L1 +1144.5',10,bold=True)
line(83,433,ex,433);txt(143,415,'6 x 280 = 1680 run',10)
txt(65,661,'6 treads + arrival at L1 = 7 rises',10)
para(425,584,'S1 mono-stringer: provisional RHS 250 x 150 x 8. Start full-depth tube near tread 3; provide specially designed tapered nose back to tread 1. C1 at tread 3/4, no floor leg at first tread.',125,9)
# upper
box(585,388,565,330,'#f5f8fa','#c3d0d9');txt(600,694,'B-B / UPPER FLIGHT: WEST TO EAST',13,teal,True)
ex,ey=steps(685,435,10,1471.5,10,.09,True)
txt(600,416,'L2 +1471.5',10);txt(ex-10,ey+21,'FF +3270',10,bold=True)
line(685,423,ex,423);txt(770,406,'10 x 280 = 2800 run',10)
para(605,659,'10 upper treads + first-floor arrival = 11 rises. S2 mono-stringer provisional RHS 250 x 150 x 8. A2 connects into verified first-floor RC support. Arrival strip is 235.6 mm nominal, not another riser.',525,10)
# turn
box(40,90,690,275,'#f5f8fa','#c3d0d9');txt(55,339,'C-C / NORTHWARD TURN: L1 - ONE TREAD - L2',13,teal,True)
x=80;y=179;sc=.22
line(x,y,x+1000*sc,y,teal,3);line(x+1000*sc,y,x+1000*sc,y+163.5*sc)
line(x+1000*sc,y+163.5*sc,x+1280*sc,y+163.5*sc,navy,3)
line(x+1280*sc,y+163.5*sc,x+1280*sc,y+327*sc)
line(x+1280*sc,y+327*sc,x+2280*sc,y+327*sc,teal,3)
txt(x,y+12,'L1 +1144.5 / rise 7',10);txt(x+215,y+54,'+1308 / rise 8',10);txt(x+370,y+88,'L2 +1471.5 / rise 9',10)
txt(x,143,'1000 landing',10);txt(x+220,126,'280',10);txt(x+385,143,'1000 landing',10)
line(x,113,x+2280*sc,113);txt(x+180,97,'2280 N-S overall',10)
para(755,345,'<b>Coordinate / level rules</b><br/>GF FFL = 0; FF FFL = +3270.<br/>Landings are two different levels.<br/>Flight pitch = %.2f degrees (163.5/280).<br/>All finished risers remain identical.<br/><br/><b>Upper stairs:</b> accepted clear per owner; upper landing approximately 3048 mm above lower. Do not revive the superseded flat-slab headroom warning.<br/><br/><b>Beam:</b> nominal 450 wide, approximately 305 deep at first floor; actual contact face to be recorded on site.'%degrees(atan(163.5/280)),380,11)
end()
#4 schedule
page('Provisional steel schedule / common pricing basis','EXACT NOMINAL SIZES BELOW ARE FOR BUDGET COMPARISON ONLY. Fabricator to return calculated sections before manufacture.')
rows=[['Mark / item','Pricing section / stock size (mm)','Qty / budget take-off','Purpose / limitations'],
['S1 / lower mono-stringer','RHS 250 deep x 150 wide x 8 wall','1 assembly; allow 2.5 m tube','Tube + connections; special nose separate N1. Not a cut length.'],
['S2 / upper mono-stringer','RHS 250 x 150 x 8','1 assembly; allow 4.0 m tube','Single central spine, not a pair of edge stringers.'],
['S3 / rising turn spine','RHS 250 x 150 x 8','1 assembly; allow 1.8 m tube','Rises between L1 and L2; tread 8 supported on bracket. End transfer geometry engineered.'],
['C1 / C2 structural posts','SHS 150 x 150 x 8','2 only; allow 1.0 + 1.8 m','Stock allowances, not installed post heights. Allow caps / diaphragms.'],
['LF / landing perimeter + ties','RHS 150 deep x 75 x 6','2 frames; allow 11.5 m total','Each outer platform 914.4 x 1000. Include cross ties / A1 transfer.'],
['TA / transverse tread arms','RHS 80 deep x 40 x 4','30 x 1000 + 2 x 914.4; 31.83 m','Two per standard tread, excluding first tread special N1 assembly.'],
['TP / tread support pans','6 mm steel plate','16 x 1000 x 280; 1 x 914.4 x 280','17 total; one is turn tread. Finish topping priced separately.'],
['LD / landing deck','6 mm steel plate','2 x 914.4 x 1000','Weld distortion control / stiffening needed; not an unsupported plate.'],
['TW / fabricated iron wedges','8 mm gusset plate; 250 x 150 blank','32 pieces, 2 per standard tread','Triangular cleats; 30.28 degree flight slope adjusted to exact assembly. N1 has special webs.'],
['N1 / floating nose assembly','2 x 12 mm tapered side webs; 8 mm flanges','Allow 840 long; depth 70 nose / 250 root','Budget envelope only; fit above floor and design cantilever, root weld / torsion.'],
['BP / post base plate allowance','20 mm plate; 300 x 300 stock blank','2 pieces','Not a drilled base design; 225 wide beam needs engineered plate / anchor arrangement.'],
['CP / caps, anchor end plates','16 mm plate; 250 x 250 stock blank','6 pieces provisional','2 caps + allowance for A1/A2/turn joints; shop design determines final sizes.'],
['ST / internal stiffeners','10 mm plate; 200 x 150 stock blank','12 pieces provisional','Diaphragms / joint stiffeners; extent and weld access engineered.']]
table(40,715,rows,[145,265,245,455],9)
para(40,137,'<b>Material basis:</b> structural RHS/SHS to IS 4923, YSt 310 pricing grade; plates IS 2062 E250 pricing grade, mill certificates required. Confirm available section sizes/thickness and state substitutions. Supplier references describe products, not adequacy of these stair sizes. No additional pair of side stringers is included in this mono-stringer option.',1100,10)
end()
#5 details
page('Tread support / fabricated wedge / floating start','Exploded concepts, not welding or fabrication instructions. Final clearances depend on topping, pans, arms and spine offsets.')
# front tread
box(40,330,530,385,'#f5f8fa','#c3d0d9');txt(55,690,'D1 / TYPICAL TREAD - FRONT VIEW',13,teal,True)
box(85,600,420,12,'#c5aa84');box(85,586,420,6,'#a0b9c7');box(90,549,410,32,'#8ba7b8');box(263,440,63,105,'#344c60')
txt(85,630,'1000 overall (turn tread: 914.4)',11,bold=True)
line(90,618,90,642);line(500,618,500,642);line(90,640,500,640)
txt(65,411,'Central RHS: 250 deep x 150 wide x 8 wall',11)
para(65,381,'TP: 6 mm pan. TA: two transverse RHS 80 x 40 x 4 arms per standard tread. Optional 40 mm timber topping shown tan; coordinate total build-up to finished riser levels.',475,10)
# side cleat
box(590,330,560,385,'#f5f8fa','#c3d0d9');txt(605,690,'D2 / FABRICATED WEDGE - SIDE VIEW',13,teal,True)
line(650,510,950,660,navy,12);box(720,640,230,8,'#8ba7b8')
p=c.beginPath();p.moveTo(730,636);p.lineTo(928,636);p.lineTo(730,533);p.close();c.setFillColor(colors.HexColor('#dbb28c'));c.drawPath(p,fill=1,stroke=1)
txt(735,672,'250 mm blank length',11);txt(970,585,'150 mm',11);txt(970,569,'blank height',11)
para(615,470,'TW: paired 8 mm gussets, cut from 250 x 150 blanks. These are fabricated mild-steel wedge brackets, not cast iron or loose packing. Quote 32 standard pieces; first tread uses N1 special support.',505,11)
para(615,386,'Exact slope, notch, weld lengths and sizes, bracket spacing, tube-face reinforcement and inspection are to be designed. No welding symbols or hole patterns are released by Q01.',505,10)
# nose section
box(40,95,1110,210,'#fff5ea','#d1aa83');txt(55,279,'D3 / FLOATING FIRST TREAD - DO NOT RUN THE FULL 250 DEEP TUBE INTO THE FLOOR',13,orange,True)
line(65,130,590,130,navy,2)
for i in range(3):box(90+i*105,161+i*48,102,5,'#8ba7b8')
line(100,149,410,224,orange,8);txt(67,108,'GF FFL',10);txt(425,231,'Full-depth spine starts farther uphill',10)
para(620,253,'<b>N1 pricing assembly:</b> paired 12 mm tapered side webs, 840 mm long allowance; overall nose depth 70 mm increasing to 250 mm root; 8 mm flange stock. First tread has integrated shallow support instead of the standard 80-deep arm stack.<br/><br/>The assembly must cantilever from the supported lower spine with NO ground leg. Engineer must prove strength, twist and vibration; fabricator must show first-tread underside clearance with actual topping. Dimensions above are a budget envelope, not a cut profile.',490,10)
end()
#6 connections
page('Support and anchoring concepts / load path','A1 requires a verified structural connection at the guest-bedroom side, not an assumed fixing into 100 mm masonry.')
# base diagram
box(40,305,525,410,'#f5f8fa','#c3d0d9');txt(55,690,'D4 / C1 AND C2 BASES ON EXISTING RC',13,teal,True)
box(215,488,75,160,'#496578');box(185,469,135,15,'#8ba7b8');box(205,340,95,120,'#d2c8b7')
line(90,500,460,500,'#969fa5',1);txt(70,518,'GF FFL = 0',10)
txt(330,451,'Beam top -152.4',10);txt(330,347,'Bottom -762',10)
txt(66,646,'SHS 150 x 150 x 8',11);txt(65,585,'20 mm plate stock',10);txt(65,568,'anchor layout TBD',10)
para(65,335,'RC beam: owner-reported 225 wide x 609.6 deep. A 300 mm plate blank is a steel-cost allowance only; it is wider than the beam and is NOT a bearing or drilling layout.',475,10)
box(585,305,565,410,'#f5f8fa','#c3d0d9');txt(600,690,'D5 / A1 + A2 STRUCTURAL ANCHOR ZONES',13,teal,True)
box(640,450,100,175,'#d2c8b7');box(744,488,12,98,'#8ba7b8');line(760,530,970,610,navy,18)
txt(782,469,'16 mm plate stock allowance',10);txt(782,447,'Hole pattern / embedment: not issued',10)
para(610,411,'Allow four engineered connection zones total: C1 base, C2 base, A1 and A2. For budget only, include an allowance for 16 M20 anchor assemblies; selected product, number, diameter, embedment and rebar avoidance may change after design. Do not drill from this allowance.',510,11)
# lower notes
para(45,266,'<b>Load path:</b> tread pans / transverse arms / wedges -> S1/S2/S3 and landing frames -> C1, C2, A1, A2 -> verified RC/plinth supports -> foundations. Two main posts remain the design intent. Lateral loads, torsion and uplift must also be carried; a vertical gravity sketch is not a stability analysis.',1090,12)
para(45,186,'<b>Existing concrete scope:</b> survey actual beam axes, scan reinforcement, establish concrete/rebar/edge distances and foundation connection. Price investigation and engineered transfer pieces separately. If either plinth beam cannot carry reactions, quote a separate new-foundation / transfer-support alternative; do not silently add a third post or assume the beam is adequate from its dimensions.',1090,11)
para(45,115,'<b>Fabrication scope:</b> connection calculations, weld procedures and sizes, bolt design, shop drawings, temporary works, erection sequence and inspection to be included. No drilling pattern, anchor capacity, weld size or working-load rating is established in this pack.',1090,10)
end()
#7 commercial boq
page('Quote return schedule / scope and options','Return an installed lump sum plus measurable rates; identify assumptions and engineered substitutions explicitly.')
rows=[['Item','Base quote quantity / allowance','Rate / amount to fill','Required inclusion'],['Primary steel S1-S3','8.3 m RHS 250 x 150 x 8','Rs/m; Rs/kg; total','Cutting, joint losses, end caps, material certificates'],['Posts C1-C2','2 posts; 2.8 m SHS stock total','Rs/m; total','No third main post; base support solution identified'],['Landing framing + deck','11.5 m RHS + 1.8288 m2 plate','Rs/kg; total','2 complete platforms, stiffening and A1 transfer allowance'],['Tread pans + arms + wedges','17 pans; 31.83 m arms; 32 cleats','Rs/tread; total','One 914.4-wide turning tread; first nose assembly separate'],['N1 floating nose','1 tapered cantilever assembly','Lump sum','Include engineered special first-tread support'],['Plate / anchor connection allowance','BP 2; CP 6; ST 12; 16 M20 budget anchors','Separate provisional sum','Do not treat stock blanks as finished base sizes'],['Guards / handrails - base option','Allow 16 running m, remeasure','Rs/running m; total','1100 high pricing allowance; SHS 40x40x3 posts; RHS 50x25x3 top rail; 12 mm vertical rods, <=100 clear pricing spacing'],['Finish / corrosion protection','All exposed and concealed steel as required','Rs/m2; total','Surface prep + epoxy primer + PU finish; state system and dry-film thickness'],['Site / engineering / installation','1 complete service','Separate amounts','Survey, structural design, scans, shop drawings, transport, lifting, erection, inspection'],['Commercial summary','Supply + installation + options','Subtotal / GST / total','Lead time, validity, payment stages, warranty, exclusions']]
table(40,715,rows,[190,280,165,475],9)
para(40,182,'<b>Price separately:</b> (A) 40 mm timber finish to 17 treads + 2 landings, about 6.57 m2 net; species and slip-resistant finish stated. (B) Glass guard alternative with engineered glass/fixings. (C) closed-riser infills and their effect on floating appearance. (D) new foundations/transfer steel if plinth support fails. (E) any geometry correction required by the 28/78 mm discrepancy. Do not substitute any option without identifying its cost and geometry.',1100,10)
para(40,103,'Quantities are budget allowances, not a cutting list. Vendor to report theoretical finished steel mass, procurement/wastage separately, and installed rates. Handrail height/spacing above are common pricing assumptions, not a claim of local approval or a complete guard design.',1100,10)
end()
#8 detailed input/checklist sources
page('Site inputs / engineering release / reference register','Finalise the selected concept for pricing now; release fabrication only after the following have been resolved.')
rows=[['Check before fabrication','Required return'],['Measured geometry','GF/FF finished levels; clear stair bay at both levels; wall faces; every tread / nosing position; guest door frame and full swing; exact P06/P07 and beam path.'],['28 / 78 mm north-south discrepancy','Current 2280 envelope exceeds 2252 ground / 2202 upper-wall space. Return measured correction proposal; do not cut walls or shrink walking widths silently.'],['3 ft turn width / guards','914.4 is the nominal E-W dimension. Verify clear width after steel, finishes and guards against project-specific requirements.'],['Beam alignment / zero drawn gap','Record actual face, depth and level. Landing touching the selected line is plan intent; detail physical connection / tolerance without beam cutting.'],['Post bearings / A1 / A2','C1 at tread 3/4 may need transfer to surveyed plinth beam. Verify guest-side RC support, arrival strip 235.6 and first-floor beam anchorage.'],['Structural calculations','Loads and combinations; member bending/shear/torsion/buckling; vibration/deflection; tread cantilevers; guards; welds/bolts; anchors/concrete/foundations; temporary stability.'],['Drawing release','Engineer-approved general arrangement, member schedule, welded assemblies, anchor details, cutting list and erection plan. Site measurement alone does not establish structural adequacy.']]
table(40,715,rows,[235,875],10)
para(45,310,'<b>Reference register (checked 13 September 2026)</b><br/>[1] Owner brief and latest selected drawing: AI-STAIR-DESIGN-BRIEF.md and 20-riser-aligned-landing/. Local source geometry, not structural calculations.<br/>[2] Tata Steel, Structura hollow-sections brochure: product / material reference only.<br/>[3] Hilti, Designing post-installed anchor connections with supplementary reinforcement: existing-concrete connection design considerations.<br/>[4] TCPO, Model Building Bye-Laws 2016: national model reference; architect must establish Telangana / project applicability and current provisions. No local compliance is claimed.',1090,10)
links=[('Tata Structura product brochure','https://www.tatasteel.com/media/23759/tata-steel-structura-brochure.pdf'),('Hilti existing-concrete anchorage guidance','https://www.hilti.com.au/engineering/articles/post-installed-anchor-connections-with-supplementary-reinforcement'),('TCPO Model Building Bye-Laws 2016','https://tcpo.gov.in/sites/default/files/MODEL-BUILDING-BYE-LAWS-2016.pdf')]
y=174
for label,url in links:
 txt(45,y,label,10,teal);c.linkURL(url,(45,y-3,600,y+12),relative=0);y-=22
para(650,176,'<b>Vendor response requested:</b> one base quote against Q01, one engineered alternative if proposed, and a list of site/design assumptions. No messages or RFQs have been sent on the owner\'s behalf.',480,10)
end()
c.save()
print(OUT)
