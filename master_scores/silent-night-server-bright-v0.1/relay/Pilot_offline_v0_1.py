"""SELF-CONTAINED DRAFT HANDOFF: Pilot — v0.1, NOT APPROVED FOR FINAL VOCALS.
Run with Python 3.10+; standard library only. No downloads or GitHub access.
Default: print brief. --show-notes: print complete part. --export NEW_DIRECTORY:
write exact approved lyrics, timing specification and this performer's grid.
"""
from pathlib import Path
import argparse, base64, hashlib, json, zlib

PAYLOAD=(
    'c-q~a?{eEXlE7bu<@+*|k{uERLDH%Fkj<YNUrp?klgZZIW=lm;l+BGqdPyo7@77f9JKR0tKFKveiUPonC`guN&WF'
    'UJ#6RE<jYc<sZv6A)E-7Ytu}F%O^ON`KJg-hhCts7IO!ExBvCo{-X%Wr%x051GX8f#+U#>n{|NhtiS+B2OzWr!@c'
    '=OBK(^prQA75TvzIkoEzrK3?>#L6!SC`hGt}ouawZ6hlK4;hYJUO?jB+H94>wS^m<z+IpqPSW{bE}B58~F8&`|p4'
    'K?<+d8-d()Dusi}s%!ae)NmM3QoM*GNSis)}l(;(koPDUGYFVCJ(cN8<e}&u4?~63HzB*_23o9zbT^C7KJ^zy2Kd'
    '+L-UH-gE7io6$Jo)VoZed-*i>xk&`@PPsEU&C0$)-tR&C(2t_BD^Ad1=jxd|_3$X=&X>@t36H?~s&9@inpT^JQVB'
    'aLFCNE~~8aKC5n%GW|zVz)kCSjppapD{B$`EiXnEdmfCeX<k)O<i9VYqDqSYbZzU0)o1GccxJs7kDo+^RnGHorB&'
    'shGwm88UE|t6zOZKb9L|MuCKkNmJdIN*O|-b1C)Q1oPDkSPB6yi3u>=q6W|@>_TS~b1G?}MR|M%w>4Mw(YTR;C}W'
    'G(V6A6bN+PT+>`U%j)Y#l7|Cm!Dq14Xq*vG|6n1#8qkKg%!hdzrZcu{06l<zqkCrC;UdUB3dM+_1tn8J>y@L2~_E'
    'nKm9{pMgW#uljJ7NN-J3XY~?enOy@}!C(q-2nN_E0c4mFb(>Srp3SPdnqV_G_fWn>Oj-Nn;6D!Zkqyhn{zlJvm0$'
    'Y6WT%Xk^US&yr`-)eK;5|vIZ%L9_ycs0r3#<B;w}k=W0~l5TLUfuhEB<IfJLB?mkxijgP@bZGm(vNz?eqozwJBiz'
    'Tk=~xUzULR%z8PWH>DhbsC`T3@E4v`=2?_g<!AVR3i2o#Kxr+OWd&j>9+?(aRF>&Y26a~6&*#wuUjG}2A;`*^^)X'
    'F&S+gq5mWe1KJU{uIt<HR5-KAB0YsI&`jg%n1WjakjG}>G7axOp?%0*O;nr3mAL|pv7<;Ap-nQWQGX;gu-u<jZ;2'
    'izatT%Q8G7uJVguTQ_E6)=2#@$>25(%aK&c{_h${rvL!bg{fW%@Qcdn@^`naeDtb`yt_iXF(gQZn=c6%2HalNs)k'
    'f!<VNYf4#o^pEK*vPzI~KOXhQ^34RF_M7#^HhnGcsZe3V6P^t4|WL;cXlOm6xP4mweP<im?zy!*C2a=S`b7&{xxe'
    ';d#uLG@mdY?rLP$uy*8GX(~yU94Fs#wP2eXG2oXMs+c04)%GP;QH84h`Q*B6tQ|mB^Z5eh-Da1QE}R0_u9&D3_6S'
    'yIjEC8xi4xz=b=W=NW%F-lX#ED_jqc1(ope;|I9StJ|pJ@BaM1fWiGFf$L-V$IE|TD=K~g6l<39>V|guQ(FDJoPf'
    '#&5iR-KW(ofk6{1whZ@h-fJ1&gy;qRaqpsvqX+E&PfP^hcoHJ!wWSG*(!P}DdnGA<ub5$~Zl_ynE8pRcZ8UtIoV{'
    'Sbk?*R@->t{=~#_1DcWOK)zgktLKWG{Qn0!ad*$C@g?ljI4QnQ-VHBk~^Rdzn}4rWeIKM9v)p^3GF8>;$_P9!VPF'
    'cxW!LG5TGgxQ0*0$cI!4OpdH^^v-*q=;+F9JG`&eHfDED@C*S=+yxituzl}hNLA_f10YXth!EaO0Hs5a3ir?XipA'
    'X7&R^@k4=|Cl4-rVvw4Eo$Ezd#d)`v^rRlwh1s6S?R`T8a{i27r_t`+kdpzb=w!0ZlOaBJ{}(NM|Cn>@us%{T5VY'
    '(;Y&$!uuPpp<}31cw?@wVtA7UFTy(z#kx&%MFnMmE_G`0n)wF5+}0;ugP=iWLM<=yLI`}3R7;ScO}{}gz#@V6AD^'
    '86^E>uRDXar-uv}lgzxwd<7whWsm;V-q3ztGrrYQ*3^Hqlj#ja6D-y%@4Al1_)NOEHzM02<!m=SQhrW=RjMN$d72'
    '|5n`Jkfl|1?b3=bILm!UWQ~b=4v7X&3<z3G~blVNp*jh@Up#nHzpLWo+h(sIj_cb7e8*g_3`9xadPh3>)(|hs5d$'
    'h{rGqh-JP8O<)0@N^t~tN;>mE{xGt0UqH`hsq~AxYn>Y?}N#{;J4eD3xmJqogv48*T=tOke<22)S1syDaAfppdiR'
    '1b~9`wca@#-N>e|>VZgkEW!XY>29uqv7p;0AxOM<MUQM^4C%i&5RP!?V&1`c}B8K0nRI95`Gs14Wzs4!Ck?4CC4s'
    'fw!q`6Da($5c+G}boB80+)9BuuEk_57ti;F^#C`E()GRS@(5u}#xgWs+~$o|21sLnKzW79T8_)xh<FSHViLM>JPr'
    'IfocO*ovF$j9KhzFpp*@NGNt8@jFqzR{YTH5J(wRGnNiy{vn%FU&#V748q1lfo^Lzp~O@hSrs6Cxc2qC`fJAqGG0'
    'B5^)Y`cCKMGl)y5^sGmw{y}8F7@L{5ZlCa+$oC~nJ}Nmf$ck?N8G9FOq_&H85n<XsW6zwqE8#wHZ-)@al}p1WZKl'
    'g=%fJq4(g;R$3QBbrR`5pIV)Ry+>~OP$4hR&LplD#YSh+ct+qbYYU@uzZE>yk?0w_OOs&bi^$~Q_>qhgviVAQ(it'
    '?Fd!D(-~>Us&?J~a7vNdf=AEGj4mbYO7mEojvWOdgBaggq15vT-t=J!^Y2u0k4Dqt-kYcpT5f?O(23k;#2yh9~h-'
    '7!<8SfzvPHl*I%-6MrP0bjGi}Oup5(EiIwL>btBuday%_Xqq-gz}<2J0)9Hp7g5T4et1J}uI1Bv>jxRsk3!==dsf'
    '@S7tfycbpYZeHg>uEjNVR{pVZgw@^ik^@qYg&^?kN{p}x+TpR-MO%+KrTkVVPSF8RB^Xs@*8JN5L_^=og}Q}c7T='
    '&MD=f48^Z_^Wuu)6-M_r*)i#mCBt7I1xM{PB8hJiuS|}P%vK0ZZ~`;nzrQJix*kB3a3?mDy;6>&lg?{x83iPN_O-'
    '?S=|9E-XE3mZL)|&*W6=9)T13@+~Z1&99+M-eEsIydV6sRw#BEbS1*70z;BEUsBrxQhadUq$9F6R)kx^t2jA(pxO'
    'edzyeXWz_Bd-1uPo6QazAq<T+r6-<fUx<{qZ#6^*t6i$BT5DLT3e@Kcmn$)uS`&Zyp&j-fykcc%#K*(R)HEe!YBk'
    'b@}$<`dy<Z<$)2=HNaK1Bdd+)K%o-u<dnjW`2yF$-9QAII#7)n%vh*TY7HROzTjp}b5AZGC+g{I3#2|~P$~LTSC5'
    'e&P2IW{YBnAiRpRF7CqKFT35`&WQ~ubm&fF<&NBSPV{E)&iZvx^oZ}83WSX8Wd5n)gWv4C!%{!rf`jk&$Rhf8>cf'
    '(r(<)zpF*#H;;UC}qg|=Ax{|z<IoWI=HgXAJ3!C4^2;9rHL@wq{Dn!)z@w2S@V;4`dveE#ZKYbG=^dFY&ao6Ytk#'
    '8>mz})F@84k6#UjadE@W!Y}hG0YirYhCsBDy1a~G11$tolRB`I!xdqRf-<oH@XqRWhPUh(~cK`M~U6rTk&DTKd&R'
    'qlQ^Z_kF-_Mf{)6tQk))3cFLzi`+t^mqV8KH(ysR|XWi8a#NP|}c+L2A(&pahh4Tm1^20+iZA26{L(S_51Ib-;!0'
    '5~baC&wSH<-cyNw-Jj?aRHF?)38-Ut73m6|GJ@ioDpIBbtsS8?)5bB<pt{FVrF*yhhNBFYcH906q5_uL!w3678US'
    '@3R)AD!LC1q=h|5*r5xcM2Jk?Hf2;xYro+g(dP#uY|t+qd*)kZpo@5}joU1#fq4MrN-roNQw^6W=fFhp}C91?boi'
    'U9E>0!9siYL;(Wu6eefH<)O{z!|C*g+mdwvO*{049(OE=@`CzEO8A~j4bwdfW%y-904lT6@`Zwz9FJ^9NWzDB^^V'
    'JkIk;BN=F;?^dJP)(@bB-3%Z6y%TI;sF+-@DttQ60C2LJOTw$d{#Tsa41@DTwSiP=Y;W$Lm0HnqG=6hH*!=h5{ih'
    '3?V<Ld3m^=v<|``c?ZM+vNt7{V<>6|8Cs4-xDk?X{MV3e6*3i_O=KW}gIo78^fBxh5c3#d%!|!y%4RaeiBIFVTu~'
    'J2sn`L|a#!e7M1GbIlcv`{;_MrYK`YMu1y_Dpqw2cnhqW<#wNEYpCmk4Yu1bkZNPVPDl|+CCDhSF#F7qy1fHJTbO'
    'UI>4=aq)%_KB4N<1b0)%Ra2&(IlK~p{4I9mg8O_kVA*CcKMs#Ga8q)K~-+Kj1UV{M}&D}aWf3^hPRb;VDG8WIy5!'
    '|m9_aVkMwE%oU4H4d)<9sp~g$tpL~x>!R*R;e8rV%1DH8RH&cdxwUPfVHM5V?|~!T7oK8Y8ztpRjkn(X}ub$-+dc'
    '`q&nL41tA`yRVgxm;dr*uNCO}ZRHPi^zElsORrfXk8iq2|5NZA^ekxQF3>oS{y|xt_6<FiSsTB}vioylfJ(cEao*'
    't1`0CgUxltGNcZEs)Dj@R~6BDoj!632e0jT);L`snIqE#a##kjaadp9<9_hEO%1Z4Gf}sQsPb5s+%r7sNvr?zHq&'
    'q=BiN>Lcz;*<@?h;P(5%Ly%NYTfRd)%oSz<CaGqwFzvV(GR8f?K1FHuG+&r_SXam}U)U#sAy&=7NF}A3X8ryeH6O'
    'A$0#LncW5_zQmYoXJHyRbD9oOPElA3?BLcQOw7((l3+B!4BFhAJ$F)=msgK5XJSmb*{g=bHnpsX_84fc^)%od<RH'
    'BhH9x1g%o!7aqysXj%0>T8pjBtYWnT6!wdz{s@#q@jv*rnnZf?K}&*!+bk^bdRm3C}YLk;1xjyYiQ;MKRv7m_1Qw'
    'q$qk!1OSKAgr<ud<t2S+ll!QJ~Z6P*A8U{v-dAx2|fI6lB0h!WA{0q<6#(4ZCm<`1>R@cTRFheAGMGPpLVI>Aen='
    '?$H4L=zuvgE8~rvhcBa;o`kQz?9<2@&i!g}sBXWPbpt+QKt2_0xsQFez0X;VqzQ9^1|SP`9z!jzHDX{9xBXCNEon'
    '3RTB3TG8%x9JV#Z-LXEwCG8DDiK&ZB2etSVro;{mnQA_phz4F$t;2@<En#m6OWGTb5?G1^U$hKWus#_&*zX%|8d='
    'S9+X5`rf-qc)jE1!gRj?uZ<AUAaA|}|n4>9?mTf_}>xe~m-pkr~0a*aoj7U3dRIdMIs7Qr6KB4*|WocFMbW*ZgmX'
    '>0mi&qGwWi>&D*E;E|Ze|lWEZ4Nte)uLOJ*}M)yg)6mfL#}(e8jm2U`vYa#jGK$a$+zrOpz10~w*~t4dq5w;)nLZ'
    '1#u1?Ux|Cx68x}23sOrCM0reqV4QB3Y9D%Ct!1<VwK`{r8sz$~ZR3F6EV1};7<1_Vjn;}3ZGFp5JQ_pN7gKcHFo%'
    'I`T%sgn|p)G(dEaE_$%Wy*^dZ=ZnfMp&VI@klc8le_HM6m$+mZ1vPCx2Y958!HGQSz&7fl4J%J?LH}(%D>b;uQ57'
    'WNN>CoKl967?{LlznnZ|=VTHddu%P!Ae5L=WRZJ|Pi0E!fSDdHaG*gbGeuTRwD?q}CMzb$zPXObj!8O<<#cZ|qd_'
    'P!Wth?qk@XU;Z8Gpi_Re=i_Q)l11h7n3#8@<K%TNKUMbmBpc8?T2gVL&cBrU}vX<aOm)^$vh$~--&2UM$iWGwZO5'
    'iu8wv~?X87((46_0fQ|s;>=((E!UC=^%q)E^$q@>Yh1z9#yaIuL1&X)iezd_pPO<qV?GD(H_#zXbGv<Sa(XJp)OZ'
    'L*f*siPEoE25kI4SoKgl?^)oil^AjWm5>N8Ht~lvvgY~vU){aM?l5QAE`D|?@YfsBhh01J0sG3oHyOh%QtPeKWZb'
    'LxY5R{NQn2K?cq&;HR&OpU<Qz0o!2$2<pWJji>V?%W`g&|_VI#4O5fIKsMxSI({<aC$p4C!!#(jJ7Y63rs^Tx6QK'
    'C8%Qch#^)z7ZOjBFJYAqy9-{2h1Jz&i9L!eoNNgySedeLlJ|HG)>rg9ST!p{>^iW<T5m$|-IP6KpOih1zR;)PD1*'
    'f;V}>lCbk#V*L4rM~@rFeTx{P+SS9*Hnp-26`?3Lma<r<G+6^G26y1rvnaot=<SL;f<>UxNX<z^hP&mKKszu_kVW'
    'ylC|%T5KVj1X@Flx%RjcR||gbRPjI(}ssVEcB~orveQPLX-)Tt%q+7vnJYZ6w_}IA6`=T*V%gXm**p^UR^Bu%MI*'
    'c=wJ^w^44%v_aZ^I7C~0M*87bZfz@ncj`0D&_Gg$lf+p~_TqvH8IdB1z3&jmQqluz!GNfi}C@JNl^2G)}&OFiFG0'
    '^I692Q^KQdH1t@pW6E)$KQVonO86R=*cF1XDndnDatxS_6x~b3@luUbUd*N;U;{gZdPWfl!;&U^cQGwWX(Qi(}hH'
    '!wuccJz_gJ$uAbW!}UAHuK765;~N9gpx5dPBow@5sDd@gX#F(79@2rMSjK8<yWM2A4Rg5?XkRj0af)({gDlc)AE%'
    'ZfG#b+ArbYUcOG{GfJresp4&!ta?9o?gHVkE`$dpFQPl4(vQySYq)ttCkZVS6X?bqB#K&nk>FoO8SEj<;fNqSI%q'
    '(zc_jrQ{fTi86&%n^VR%`avI@rzq_Dp1ug-n=@SAPJH9E~rvIr1jATJ9rpSHJ_NdSU2b(J~1VP8bUQmhvW_vsH=B'
    'rSOjRxP6cYRdYJ5%4v7x4f6~K08AY<pP%QkDk{~doYMc(K7wR_gF2|s%C7BVU-d(Cll9_s6QzNRz>5%9Udwr_SV='
    '@m(0MpV_kp@O?MK^B`-<n$*3ga7f_s<ILkhh0Ddaw)Y>|KmSWm0taVru3FKRv7m_0_PrOR+$`<E!a$oQ&_v*;8#y'
    'n<ZuVp1#N|DW!qYq8=n265lXfTIt>%ZSX40bN4Xk(N&DTuP^hF8BB`p>`Og|7((4GLU~|7wHZtnAWP3$b}CS2Dy4'
    'fwD3hI&Asqo~pe;UQ==Red!=%(_hEVs2P$s)4LplakEzE_5$P^~UHlP-P90vX1p2?8Nj>(XYz%<lmFMS)C3Tp8wO'
    'nsXgGTke+4A~>Kj4{~#bCfh7C9)0@k<mg_$ugr+#ivMi>kwsgd)U|a;PoABEDYO(m#S+-{$OMuz#_)hf7Hg5tyh9'
    'Jb|yw2dMb`+R<uu$Y$)yH)G|;b1<oGCB4&r*HSPfv4bc|$`PdH1EkKnjGn&nRYE%!H3dz?uQubYJrVZOkS%k=#QQ'
    'gzgU<26Qu;C{G#e(Tub_!4}n7(hYojr`B!JhtxQNA8c?_=A2Q!JXEY8!rU0repq4f9k;$DpdYZ$8Bg3~a-15y@pn'
    '^+6mB_SAQaYY<9I88(R#BKC)8n@wWun^=bIkyz&Ow>N7zN??5?c&KHlfOR}Fbg+j@h2-lSNBdYvy@zca?Kv#?<AU'
    'Aa&G4|GdC&E`1Mj{bgdgw>;+rc@oT6OgAk+Ho<CHQ`lZ{T?{nGZhJLi{R<gv9(gHUFQta5MhsZ32a`+Rat4;MKQ='
    '(~Le1X(TNVY_{bKrS<;`=mm0cTC!0ET?;$84W^-sf#IXima6ov0PgZF}QoDLUQ-WD{%y{uC9o&VA__U0#*&C-3II'
    ')S$hVhRrNsH01Kq`us~XmnWUI`dQcCjR`tNxfFk2z9u{cpF-8rc?vV;<Kw6b*gJA)-Z)8hPLFyAzt-5Evo=4TI`>'
    'Ozb2g!h8?i;p)r008N_-GI6XZV<N=Ckf}Mnhe$2HH2BAx=@Q!8TNEAE%T-+fZ@yEWeASLV8^!(LxFxP>wfPaAW|>'
    'hy#6F#Q+Qa^ssFeJuUQe3$Xe=)zKHp@s^G@Sa8FDss()pA*N`spieI}Q#9R#NZ*ucB7QXL?-t1;EY92?Yp5xX5Zj'
    '%vB`9NMwwYbrO^I}yz(XV@pd4>d-$RhsP~W95w2{eThV9ZPqU6lLYG&MW&2*U|31(;?(<d27&=8c6V!O$;^c1ApZ'
    'gPDC4&A&xnUc0=H>#Lve0Jp3*`dCjT!=*vGHg3J=9na2e|k_4X}U2iHju62+tdosEa;HO%Jo#59!?ixdjK*loQ@H'
    'bY$z_02<fdHsI)%VV6^R!RN~RIt%dsTe<2o3$FSZ1m=;X81yapun-#f~#8NuiV6+Vbs;kQ>GVIQ<fI3D@lFPVA)}'
    'HECHiU1Jev54wNVQS-5R0a3>8VHq)26R4nNTu=N=F-vwMT%ue<!F1(}mQ-8b2}#&0L!f8S3E%GDCg$$k0PF$}nvA'
    'Nam^;WwwCo83fVOfi`_l%O?|J@rf-v6=+~IG2G32RK`V;$my%qFS^lm14FCDD27;!BEw=7nbFRXE|UEy5*BQOb$z'
    'fx$_9#5k2wq(GC9Ps7)C~2Vu(}=P>yfGhLV#$h+}=w#@~_b=%C%zR&2F7q7d8cu*Imd4UI-^o+jG^hG&HOriY=A1'
    'lBWb(?e#IBz$;mAHXffl7KUhbn^o@)a7aj`|<;eQ<Q74xW)EyY8iZk^inR8Ug}*WB}G^tY;cRsQ=<5f9$**hL5pF'
    'Cxy4w}B4dOaBGugD<m;Mf0`%_ty<+2hC`UjV>P~TpImHZfikX>H+)XYe&+qSqbekpb$6%^^#n^_bEk2d0XR!OPi{'
    'zKO-xF!?iiu<J)MncpzNaSw6q#<T_X#xus_*HLO0#WnkZlMd7*fk$L6osNm{06uy`*oFWz|J8Ol5Lt#%@@jps218'
    'Do~L{lPy0LDhmvuYR=m%mAyCVXv65u5IX)9L<K80+<?U?Gv92up_^eUmFI=i&ZICMEL3fr!LbR!6aY5R5ICj^Kud'
    '=7O*T=#bxc%ms89*f6@ZJRDr)(uPy-{Ejh2qBEn-j{wp+wqV>@yk?FV*mPk4n<0gH_@V7qd&z-*l1>480{AB@Ebi'
    ')1FcAG|`YR08Wuv|OK~UWIK`-9Az+hi|k9t((5<x_;-T>ZGF$-mrPLsmI?_bp=tz>R~hQ*k0AXZ3l)}^|gKJT(aP'
    '#qYbXcFtB=#Zfkgm|JD*zv3jP`>gqW{3n^g%KkDXzAbn&Hu~+p&fbIBk*xu?bLlvw~48c-855&#hT%X|1$}5HnRb'
    ';-{$2L~?9h(|b)x6_EPH34_%OWecSn@syX=R>n9S6uXT#HcQN^B!TuA3T3klY__|7JuFy<zoMXaid}<pLzEsHLc)'
    'Wu_wg)X*MqzGwwfMjIkaa(rx0X<u8C^M^vaznSb~D{e$;qpq18y1EI$)5i4GU8oz^j_qL00x{P`Mj!)?!yd#;HqV'
    'tr>Eo-LhN8k1$?Vf2RJk&v1r<+?>jATRttcv7k=#B$wlBEvhQyHT1Na}0Ag>RBRm<+<I9Ps&mY{-F%MZ~v-N7Ep|'
    '1i$)bquh2jtKY$bL_Ar5k57Wm}3v*e;DSXIto?Yt8)luabO$Si$qptRQvspvwm}95YkF?8^UpsDUTMR!j-wE+I1^'
    'S&KPZfJdDd8eI&WzD3kS&A$lLnYT)}m8#vj6+Q>dO))@H6P;$e3T?^TAJ|Dqtqf)#~oG%u6W)+|&PoV(TT{N9?mH'
    'GQ$M<>zUU6FrHrsMg2k;dh?yp4#*cvBADIGzT698P@Snb>w5!yjq~v(TPI{v=8!ESSt_FtwqVb?MBV#3Y&e4o&Qs'
    '&f=5bfB%1_>>w5'
)
EXPECTED_JSON_SHA256='ab3405d3f691c008718fbb04dc196d6d03c9ebb0b349f7de061d1b2c10888e96'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--show-notes',action='store_true')
    parser.add_argument('--export',type=Path)
    args=parser.parse_args()
    raw=zlib.decompress(base64.b85decode(PAYLOAD))
    if hashlib.sha256(raw).hexdigest()!=EXPECTED_JSON_SHA256:
        raise SystemExit('Embedded handoff checksum failed')
    packet=json.loads(raw)
    lyrics=packet['approved_lyrics_document'].encode('utf-8')
    assert hashlib.sha256(lyrics).hexdigest()==packet['spec']['lyrics_sha256']
    part=packet['part']; cursor=0
    for event in part['events']:
        assert event['start_sample']==cursor and event['end_sample']>cursor
        cursor=event['end_sample']
    assert cursor==part['total_frames']
    print(packet['brief'])
    if args.show_notes:
        print('start_sample,end_sample,kind,MIDI,syllable,word')
        for e in part['events']:
            print(str(e['start_sample'])+','+str(e['end_sample'])+','+e['kind']+','+
                  str(e.get('midi',''))+','+e.get('syllable','')+','+e.get('word',''))
    if args.export:
        args.export.mkdir(parents=True,exist_ok=False)
        with (args.export/'approved_lyrics_v1.md').open('xb') as f: f.write(lyrics)
        with (args.export/'timing_spec_v0_1.json').open('x') as f: json.dump(packet['spec'],f,indent=2)
        with (args.export/'Pilot_v0_1.json').open('x') as f: json.dump(part,f,indent=2)
        print('Exported inspection data only. Final vocal recording is NOT authorized.')


if __name__=='__main__': main()
