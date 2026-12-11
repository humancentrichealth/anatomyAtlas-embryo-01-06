# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Independent Carnegie conceptus surfaces in a registered teaching frame."""
from math import atan2,cos,exp,pi,sin,sqrt

STAGES = ("cs01-zygote","cs02-compact-morula","cs03-free-blastocyst",
          "cs04-attaching-blastocyst","cs05-bilaminar-disc","cs06-chorionic-vesicle")
STAGE_LABELS = ("Fertilized one-cell zygote","Compact morula after cleavage","Free expanded blastocyst",
                "Attaching blastocyst","Implanted bilaminar conceptus","Early chorionic vesicle")
NUCLEI = ((-.0035,.0015,0),(.0022,.0047,.0008))
K = .6
PLANES = (
    ("midsagittal-blastocyst-implantation",(1,0,0,0),0,"Midsagittal attaching blastocyst through the embryonic pole"),
    ("coronal-bilaminar-amniotic-yolk-amnion-oblique",(0,.6,.8,-.00312),1,"Oblique coronal section through amniotic cavity"),
    ("coronal-bilaminar-amniotic-yolk-yolk-oblique",(0,.6,.8,.00360),2,"Oblique coronal section through primary yolk-sac cavity"),
    ("axial-chorionic-vesicle",(0,1,0,-.00031),3,"Axial chorionic vesicle and connecting-stalk interface"),
)
EXACT_CS05=(0,0,1,0)

SOURCES=(
 ("https://www.ehd.org/virtual-human-embryo/intro.php?stage=5b",2005,
  "Carnegie CS05b specimen 8004, amniotic cavity and primary umbilical vesicle."),
 ("https://embryology.med.unsw.edu.au/embryology/index.php/Book_-_Developmental_Stages_In_Human_Embryos",1987,
  "O’Rahilly and Müller developmental stages, morphology and series limitations."),
 ("https://www.ehd.org/virtual-human-embryo/movies.php?stage=4",2005,
  "Digitally reproduced Carnegie Stage 4 attaching blastocyst reference for attachment polarity."),
 ("https://embryology.med.unsw.edu.au/embryology/index.php/1987_Developmental_Stages_In_Human_Embryos_-_Stage_6",1987,
  "O’Rahilly and Müller Stage 6 chorionic sac, cavity and embryonic-disc dimensions and substages."),
)

def norm(v):
 return sqrt(sum(a*a for a in v))

def loft_oval(rx,ry,rz,x=0,y=0,z=0,n=80,count=17,sculpt=None):
    # Cosine station spacing keeps the native fan caps small and the surface
    # smooth. A cubic loft creates all triangles, with no retained mesh import.
    rings=[]
    for i in range(count):
        p=-.985*cos(pi*i/(count-1))
        cross=sqrt(1-p*p)
        ring=[]
        for j in range(n):
            theta=2*pi*j/n
            r, dy= (1, 0) if sculpt is None else sculpt(p,theta)
            ring.append([x+rx*cross*cos(theta)*r,y+ry*p+dy,z+rz*cross*sin(theta)*r])
        rings.append(ring)
    return rings

def angular(a,b):
    return atan2(sin(a-b),cos(a-b))

def lobulate(amp,count):
    return lambda p,t: (1+amp*sin(count*t+.2)*cos(2*pi*p)+.28*amp*cos((count+3)*t+p),0)

def blastocyst_lumen(p,t):
    # Reduced superior pole and locally invaginated embryoblast surface.
    pole=max(0,p)
    return (1-.08*p-.19*exp(-.5*(angular(t,.9)/.58)**2)*exp(-((p-.42)/.54)**2),
            -.0029*pole**1.8)

def cs04_attachment(p,t):
    # Polarized broad trophoblast attachment dome. The feature is part of the
    # native tissue wall and is oriented towards the local endometrial interface.
    return (1+.09*cos(4*t+.5)*p+.19*exp(-((p-.73)/.23)**2),.00115*max(0,p)**3)

def attachment_crop():
    # The embryonic pole broadens into the local endometrial contact crop
    # through a continuous, registered native loft.
    rings=loft_oval(.0106,.0109,.0105,sculpt=cs04_attachment)[:-3]
    for y,rx,rz in ((.0107,.0058,.0052),(.0116,.0062,.0054),
                    (.01235,.0107,.0087),(.01305,.0146,.0119),
                    (.01420,.0146,.0119),(.0147,.0138,.0114)):
        rings.append([[rx*cos(2*pi*i/80),y,rz*sin(2*pi*i/80)] for i in range(80)])
    return rings

def cs05_outline(p,t):
    plateau=.12*exp(-((p-.48)/.35)**2)
    return (1+plateau+.064*cos(7*t+.7)*cos(2.7*pi*p)+.02*sin(3*t+p),
            .00031*cos(t-.2)*(1-p*p))

def cs06_chorion(p,t):
    return (1+.092*cos(11*t+5*p)*cos(3.3*p)+.044*sin(6*t-4*p)*cos(5*p),0)

def cs06_cavity(p,t):
    notch=exp(-.5*(angular(t,pi)/.38)**2)*exp(-((p+.42)/.55)**2)
    return (1-.49*notch+.023*cos(3*t+p),0)

def compact_relief(p,t):
    # Native connected tissue envelope with junctions and furrows. Multiple
    # rings of offset blastomere crowns produce an uneven compacted surface.
    relief=0
    for py,count,phase in ((-.56,5,.25),(0,7,0),(.56,5,.52)):
        for i in range(count):
            angle=phase+2*pi*i/count
            relief+=.225*exp(-((p-py)/.25)**2)*exp(-.5*(angular(t,angle)/.23)**2)
    return .94+relief,0

def stage_controls():
    controls={
        "zygote":loft_oval(.0092,.0087,.0088,sculpt=lobulate(.022,3)),
        "morula":loft_oval(.0089,.0083,.0088,n=108,count=21,sculpt=compact_relief),
        "free_shell":loft_oval(.0104,.0098,.0097,sculpt=lobulate(.033,8)),
        "free_lumen":loft_oval(.0069,.0067,.0065,y=-.0009,n=52,sculpt=blastocyst_lumen),
        "attach_shell":attachment_crop(),
        "attach_lumen":loft_oval(.0069,.0069,.0066,y=-.0009,n=52,sculpt=blastocyst_lumen),
        "implant_shell":loft_oval(.0140,.0165,.0135,n=100,count=19,sculpt=cs05_outline),
        "amnion":loft_oval(.0056,.00385,.00505,y=.0052,n=64,count=13,sculpt=lobulate(.023,5)),
        "yolk":loft_oval(.0065,.0049,.00555,y=-.006,n=72,count=15,sculpt=lobulate(.022,6)),
        "chorion_shell":loft_oval(.0168,.0141,.0165,n=100,count=19,sculpt=cs06_chorion),
        "chorion_lumen":loft_oval(.0123,.00965,.012,y=.0004,n=78,count=17,sculpt=cs06_cavity),
    }
    for i,center in enumerate(NUCLEI):
        controls[f"pronucleus_{i}"]=loft_oval(.0017,.0016,.0018,*center,n=28,count=9)
    # Distinct compact blastomeres. Analytic gaps delineate cell boundaries;
    # no fluid cavity or recurring cell-number threshold is asserted.
    for row,(y,rad,count,phase,scale) in enumerate((
          (-.0048,.0038,5,.24,1.0),(0,.0054,7,0,1.06),(.0048,.0038,5,.55,1.0))):
        for col in range(count):
            t=2*pi*col/count+phase
            controls[f"cell_{row}_{col}"]=loft_oval(.00150*scale,.00180,.00153*scale,
                rad*cos(t),y,rad*sin(t),n=24,count=9,sculpt=lobulate(.045,3))
    return controls
