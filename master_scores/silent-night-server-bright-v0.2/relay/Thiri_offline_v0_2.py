"""SELF-CONTAINED DRAFT HANDOFF: Thiri — v0.2, NOT APPROVED FOR FINAL VOCALS.
Run with Python 3.10+; standard library only. No downloads or GitHub access.
Default: print brief. --show-notes: print complete part. --export NEW_DIRECTORY:
write exact approved lyrics, timing specification and this performer's grid.
"""
from pathlib import Path
import argparse, base64, hashlib, json, zlib

PAYLOAD=(
    'c-q~a?{ecdlE7bu<@=IM$sQ5}LDEzAVRrt-R~b*rGs)KNW=lm;l*JoK^pey#-mO&aJKR0tKFKveiUPp4C`guM=0h'
    '?j#XsN=jYc<sZv6A?F3BfZK2P$q%d;=jG*8b4XWx>%NV5f;u`kH^IFBYJoE_z9GT~SKaCLKK{rg}4XT807{r-#f`'
    'Q4B2&)<By{_^_j`rTXWr<+f2e}41j>eIFLr<<#H@2zj}kY5)!*(|xV;%rgo(X7late^7iE-R9;6~*N;npt_YxP>b'
    '|xc~mw|9+qY>*LkiE6elXi1~2!EQyMQ-#<z7Is7|^QkNIME<Tr0xhyWN=<Y7hzQN;W4|y6}-<%8kl@;aUsq<t}zW'
    'kazyeyOXUG}m}=jr11W%An{Ji@yE^rg8Op7%Dh7FlWK$zq)3)+Aj((Y|GIG%Ku0p3SXtnikew6n{-h{tZcy<lhqO'
    'AzS8F3b)+x`xd2DJS@s-Ql$S#a(HO<t<mh#dSlI_|H<-!#a;#jYn+uO6#4JVC@+)zKV94UZuK|yzQ3^Ei`S2$+$v'
    '_-ePNZ^uM6!SBHiQK-@mdZ*$l3QawZmh;Vg|)C`~lKn<dt5o{k6N^CI||B(Ve!>vowGMN>+6_BffPAOjDV77YfrZ'
    'CgM5V_?m*MK-VqJs-gXe|q!L8s`tzpI`s-3La?X8K6lflO!$+E6c4I-uo3E`R+HU-PwcX2R`8sn&i<uDXf>4!{`M'
    '+Q6x~MWB&HfRT%+TW{r~DbWvEr>SrsPSVcNZ7IE@2&X$YvJY8H^zhr5gSVajRUszG|m2N=c$?(KqK#UVBTNFtN0#'
    'coZF9-r#{NcGit1kSsNUFz|yjleBQBvL~$-?4IAt_#2<$cx^280h_SUCvMdA2P1s|D=^m!GS}7)k}@$*XTUAA#JC'
    'U-4h-0#?5zzs0j<0hlkW*Rxq&$^nSleKLc8;Y~%hh!$n>EBt>9@+cZWVa=CC31TT;ndVkh6zS~(>a2K}&7u)}{ym'
    '5x$jXKFB~1#^;L^o15haB8C%-OMSH80D(lVY}@szib0>rmS#|el=^C(`<ImkjWkBULvEbfwsi{E{gk87D(EEjPam'
    '7p-JyIRfx_vd#v=K$}O_4((U^RH<M4BuY;aQ;8(^t@b7XRoXuUf-P0m(%k_0wsC(%Q?v7uZ!;zE_W6*F#)_TNMTK'
    'rJOSB;YtFy?d~^Mm3+vBN0IRr5W;3V;egl+3d<d_E*Li$tU0JtKqqAgSU0qqDJd2<~^S`g4=HRmd2o(4Z#3-3%&`'
    '88vBMutA1)B8uVG+$ilf=tp@asY}ngwT6=F3=oY?;;QEKn#TKm~HY096{zpw(MR1n+>m5?L+G9-wg7Am3S@Lq(5k'
    '%`&j2%Q-x~mJcokT(aX?w%{Mf+f%mq2KU2jK_7hi@);iUW*U|J+h6_{FnAaxaDNQ{@$x@ZT8iHQ#hRqNuAz~BNXs'
    '9VBha@Xp9TNgMZ*7za#5<}H(tHP9hXG-<L{spprS8Vs#XYu(59>6)xE@k*SaJFP}Dfd7hE`?B7TDI;1}o>{`~3Y?'
    'bY=M>$?bqy_|C8Q#GycFQMsIZEum@PRoHMG%B>fTpYqP;0`D(fSM1iS$121GE9;?pbo!Z@SbG}4dek{UEK+dC(Yw'
    '!%9X+`s6u$e2O$Vhl{x73l8d@EjdEzj57wl*;<I=poFAvRX$g=)&g10KAH>IPF82EfG#J#Y#a|$_6cl`#f~vWnrX'
    '_#ECw@I>&PkcwL8SwgY<WB74H%TUReXi^3(pZ+PH4b58z*wn^Ry5p6b%3=Id*=Fg1^m^Xbuf9`YM#kEl6h~RP1t5'
    'mHR#D$GR_sK81HSTs_B7r|`vGS;g=rb6$jxAc|Fs=2{BM0R8FM;x%&*zf7x(Za~nWGNG2|SuO-VPs$}o(5By@7+{'
    'h>`;X5q|9J+T3^dtck==oWW?-ZI1q>O>A?I)4qC5jZ&WBuUrzQO6*fezGu^Wt?Ny6;WIGQ-bp~1vYXk`17vCC*^k'
    '15<*F8Mpf8|ZNQkF!fkZ8!_PX2LtNg?Jn}|MKn&Ts%+5>5$oQ>J2^n{V^-55cUe3gog3cr_Zl{v_4(`_}{{u;!Ok'
    '8dkT{Na@7R`%c}mP`v{aiG_~;(npbVHL^F6I7&iQ!m0`ilk(9!kgRYFfPw13k4q6+E&$~WehGahEx@!S_&Do_>pD'
    'C83^5HJwWqb2+NH~CTGKrS6a#$H1!`jdoj_&4Xm#)43UHO4}6{Bo8kM7Pc|N76f60Cu<OYvs7ZdjE`oM_#Mzv=hE'
    '>LHFpT+(`yPlM{y+9gDuN9^DKHaHW8#4ug(>V+;JK#;*1=;>kgA`h&C>Ui~%+JZQ{T|z%O%oekUp|Er63*Z5NwFe'
    '=$DF#l+&7DDIYrwnG1@!iCQ+0j17;@ln!vwT{0<uzO&_aimbp&5iSxZp(WiFKJur@v5^SRvwbzF(bP%fVD3ws707'
    'NzTFRpk-F2n|Gn#*15j(aI#MEg~qdFrtfLF^!1FKp;lYV&ZY&$KlBLosn(FG5kaAU=rG+$R9<?hy|kw4aT+|1TLM'
    'pqnIRP-=T>e(@A{RJQ8%#a5T$C@X#bkT#wr0$%qi*yS@|nlm&3LYsa?hhf(CP$tdyGH#cqAk4Hgl6VGwSEMjEDd>'
    'RL~?}Q$4$F4JS5;|sJj>4_Ngdd8Ic34^U(4>bEH<FWaT?3#bz~ba;q8I|HbdokdLFKHxgJE5YaTYJ@#{VBytxK;f'
    'UHZAwrGFB-l&jhoKh^%#*cv@pUqE5Lt<~|HC<m7)FJ4#{T=t&p)7M~&K$HKN<naI3c?so!UKK8#f~qgU2(ySy*bA'
    'Y;Yq#gci>8a^Dx`LPD$Qeo5A;Gj{`JZ^8a>pGK@u;8mD4B`xcnL}nUCOa;t#}|F8ICI$$j<M!V)^HddkZB0LwU!#'
    '%XPt+$~2S;OFCP9;MtIfiL6+WHx@VzLP<HFS?-@FDeWD>cxw$UP*k!MmvCC(P;_ri@Iz9e$6A+z~euu-?QZhby*1'
    'fnr&<ZeqD!^AWDwf36K7webScS)L}eSpS_*=z^~oHfDje`s0p$0SMiDG=jZ&N#+4VQGk0&`Lh#Kv!Q@*i+7q{m!J'
    ';nO-SCBI+R|`?_>h(Va$aWV!WF1S9)w@T9g2sfl!qQbS=|9E-X9h5G?_=DYwj>3sxcTb8uLkvW!${Ge*5mmdVh5d'
    'w#6@>-n{<tGk-8L%)|8$w;WbuGLKjbs-e)f5gzHgxZCrau%6D=esCq`r6u}9?)?sgW865yyrlIg#BiMOIv)z8LvC'
    'C_hvj(#7DE42jTyCn^Z&M1<+Ub{MGp$4`1$(Hr|b7uHy>+VDG%3(?g8$q+-q%=2?~{P@2e2D%vZP%o(5u2*Mn-%U'
    '<N~VQDX$DHU>9s>SuBpIa4oRTOrjkgG$lgx_XWLYU)<CP_bcjP(A$e>>aPNm0%82{@QQO%qeU~Iu9p5a|z+iK>W='
    'ceSJI>6)QeO7!^V+pev~UsGg9<+-Bf|IJ`o^H-y@%Ye5VzRt`6mGUWYpUX(-NJY2sWd~E2GXHn~iy0<RVL>O+;VY'
    'V!*`!@5e_(?qdwlTS4r|_&BLqB=eoDiTD=@rlQk-%9SKpS}qeruk*@wa%^>=d4r#c9Bks5~WtI}?QhJ+XYMICb&d'
    'f@j5V%`;%M&9i1F^Ym)lzvgK-Jl{OV(^Ywj9(@h8>fkk?P8ZMu^!+SpF&&&3Y6Wo(HFQ}E>I$F?l@V$vq*R3p7R4'
    'HAWh`k(NiVf%1yBOY+O2*CPXS8pJ_9|R8m$1XfjZzuw~5kryJx;>KkunTzwJ--8LH8mp9Ivg+lq7rPZ>pVO%*9qf'
    'mY7YnrZDEX;9tMsM5V#e$7z^OWSRK1yKRZ?EZs&A`O5#4=X?_w4mid)Wqc~@QB@2ZJuhUIRtSeR&SF_5U7p>X{zl'
    'lT5Y6d_`aUa)^)Z%*kGiQZR$&@F3&!?f+3nC;gGOxR0N185in{9RI_~3V$HMpdxMGA51gTDQ8*M)D=Ty|&QMh=Tj'
    '10TUp}6=1}a7uyE{N)u2N0_mFkMZLk!;#Q9F)pX8Dqqp~lB&*HopW4SKp4g6e6euj2)6!=mA*LiLy-RLxcs<K2?A'
    'CLOM@(!OF1G_!(tMQyBJ+pcgNVq{p5mSIt<c11OxpmFtf<a)6m*!}IbilYS9M-1VHp$gW_6n>6i4{5J8d{k&2X<K'
    'Z*ZZ!KO=(5=OCCWVk!79#cTNn;;j4IA;*=%AWZC!El;Rd_SHCHt5(G^WaQO1gl05=3xtm+u>7FadQ?IByNp{@@$*'
    'lztms*M3VAw?vWAfv#->@!2^b`A(_VZOPhBSOYh_gCB%M42iJ5UL>}sIEhLP4#f&Y&FC+Rbo4Bleht>Ql-?8D(xI'
    '<Gp34-wGB?J0BVLZ)Bq9H6+abfXez3jO&q5Z)YWp2ZeQc@8sG`A2AZsLGp&s^L}ZoPrd^e0y2%*#0NXh<d;+W$MH'
    'wqHd(jY7u~OR*tFK~>)<~-rN!{*SA0*Y$rY{Kb5Uom)`3uLhO|@#EBIOwOrFsCZy0-yPGnAo*Nb_IuQ=yWe&rlEQ'
    'wXN8wz-m`ct$<Kd6fUsts5Dpe^oYCysP#If3}PH^`%0rNukAx3xfj(k$8M*M8mkw2boH{9@YM-q@}l9VLUoBDRLy'
    '5wL);l^cPDrPq}uca@sNc(4LucUU@E8ji2G7D+3Iz;-M(-iB-PWF?+_1jg;{_}s+lWHTkeI7aSyQ1QCdCC7bYIo6'
    '*9~h_RYFN+Hx>bNvWobZhwuM580dmsNS_PWSv>VP6g_l%BkjBOe3lJ*Q?aK{fa)cex|K6BMkF{eIFCk(6pb@Jd1g'
    '@H&l4{_!-J7)7@YnnZ;}XDpUhP4XJ8&a0797s?SlM`r0HW36Pk&hMtNvFx97_igcp57L)Bf3%bL6J3YF`R#B9(Vs'
    '7w?pn^5DX}_@^)MpDZCpWC;EY&K|on{WZtJ<_FQWE+|wT0LeX&4wS=JDEL0qT_gXJkqr@h?1M8{_y(Fl&lytgeks'
    'V1`KWiWpEf!%7T{Hm9FJYko3NWXV~>P6etiI`bQ#A07j$`D|k;e5DQ(>^6nHgRf+N0;t-;GconkhRQH0RUKikf%^'
    'V2sG7%iyFb)zY_=0nbu>TNb&$!+2B1RKQ713ApsG1+Yl^#LeTGZgYlIS07nu%f@F`4*Z4|xcwR|=a5xk~ag${RH!'
    'd@SiwAUOZuoMZtXc($s&B8C9BiP3cH;t@jxorWKYC#w-MMlFKhAP;Q{c*wWZxIu0-G`Wb&@JMcxm*ceSJ1JzM7hT'
    '!NQ-b0tDLx=QHx+tWDzrS1I~L|MYD|x_p~*AuIC{t+(p*(5tkYH-OrEfw#{KDu3B`9GMm>zsBoobvu<o}SK|nhx<'
    '62+&A7Q(oP5Jh1*)u)^uh+{pWH`)K835nj9rZrK=pMg#r!ucTAonFf7=G?Q@9$;+|@V%Ro#K}F(ZRw4jfgCjBThs'
    'iL1d3U5(>2^>v#eKqfL8d<s)fnaJ?g?%RjQm~LUXU3436%sgn|sV#slEaE_$%Wy*^dZ=NjfMrVbP%ptA(A5aF_#u'
    'h~&^HWKus-?Yf_(y41B;ShWeij*f$Bl`B9YGKiW8Tp_aIaI&FhphgeFt_WWSs|WanfO9y_*{sS!#{DYD4D!KX4cS'
    '>*ogm>w>0phhS&MOI8S_*AAQD<;UkxsJ$=Nji+>bZ;}GMkq05n9>fB^%Ab_6GNtZ<vSvK<dQf6Sf(ptESk1qsDL$'
    '!rX_o(=;@VK)gx&s7D?-3k+iN+B<=HqdO)?RN5)bg84+`_NL$xorrrM@sgHW3RefzRj0RZFNCz1VbBSxJRrk!%b5'
    'y;$zX}MnRns&;+_#3Jiq>QOM|(&=qambXW9=!8nz~#KVb_#~xJ0=pMEs2AbxIjr)z8?x8igP!ka(i!b;U_X8?3h-'
    'vUVJOO1fq!<+HVstUV1s6{<<z9)hGnnl7cZJ?n!Fwp$;N)&wP_4yIyUBx#SBwKGHN>PdU<<(xhDgYNEdmqbX%hw5'
    'kwL&Si!pi)c$dBh-PB|$PFiM;NTogp1=P};qaRiatMo{LNqHw0CzCey?O%Z0=f<x5zl!}fyLeqnXBSz?bO3nv?b3'
    'RdPYL#&#WA$A^EW34tKcr;}X*(YVs(HHvE9A&VWWz3KTlrD2g-@zW#c*7zET}Ip4D?L5((4&4=_DXSya*xNbibG~'
    'jUEd)lonku|(x-K$eQJA%h~;J+u+NSjuwV0&fHGu+xM8OPrPL58+2D5Xg0$1=J^@gs4G()*=vTu|1sWPT-R*2We0'
    '!KR(Pp!lZiD#nlDfan)}y~XA6fP4V$ol2U<Z8%d$^IenxncG39_{avg)<kZ^Q_!W)pLaPXM+%!^8<Rfv@F4@qEmI'
    '3y@qWZeTV>)J}#}Zx1D<TvSeM@Z-!A&7A_R?#5y9bqz%Ytx<d(K@uX}%j^8A?YFwUxIUNydc>R;V$&K}1fCnZrt+'
    '!<Etj$>up89pXbgnfqz1E*<){rkWm_EEHdU=!#Io2DPV$Sz4sqR%v1>k#b9`e!8uVJ7KtjPAhALP>`wsSy4jjcYR'
    '#V$;C$p`Y%auU8lG%z&lzSXxk!JHcwG5%rsAfAY(l42`B&FIXvD@P?PB+1hzDl!ZC__c2G#Y*iRL5*eqn#EhmfON'
    '^P`fqv36N?N8jK)*aYIi<YUUTW(;~^fM)UUuTi86&%n5)J%`avI@rxUFDo``OxSbG*?}RGlLs}ngu!H*nRr86Ni*'
    '<tz;uBM1)(sk_Lvnix)YZE*ECRG)rvmj&rPMqf676UIq=$bpie#CgSokL;L10MLI2}?a)NSHjPC->mG9yO4+f<Px'
    'Gu6JPMpTW{A<;he`c#|8WFC?LrlF@I4NUc^mbZs*&n*pw@y)usXN7ji+ry3??7~`m7h_SG6y3d;+IGLO9@JOE;x5'
    'Gk^_H)u$8j>gD`!WwF>RKV;d}Zbv!qnp)wjzAM$#ei4a23C?#<B#ufjZc4|9&LV)T7|nUBn1Qfy~m>Y2@8?wky%X'
    'F#<XOco$Z&l+|rP<83q=441@&tyns=VVAHfEs9v&ltM>w8t<hRfAkMr|ltoCPN~-Cqp^~RV~bgg~${p#WtW8fgEO'
    '3_lZy@J0?Rq0n<>Mz4UElDyYGyF!gO}vXp1v)G}m`)H23k_cq#UjuKc03CL&|s$f~rcd&<xQ1<m5czp*O3B$JFrP'
    '>OSKNi?0u!phLAC)O(>y@C5oQbiAj*26i4eb*o7fSOwwG7m#MX)EahuPuxjN3mIQVmh2iX=m60IF1(k<b0ys2(s8'
    'lCN*0?7P@J8@7+K2#_(Ox~H4Lda$=)%})Y~h0-_d6rgG-eMfc~vS%VBvU4J&6F}8t>3wXoZ;HjzQ+2!VZJ<7dn_-'
    '>^=@e8o=gp^>fq`xJE#kP$s6L6C!JhkGaWz7TDZ{2PLd5>?Y-I|gBdrYCJFN`aBdyHwH#e&}N??5?bf{sdfOS05c'
    'd!R^GxTkveJr5f!?um~)PVXw7})*Y3=a#L_gud{?C$F!_yNx!zPaMWCCWVxGO6FZPALO5nbddpOWNb^oLz#CTpw4'
    '<)Cgs!$Qt(spUTu^jr+4>dbqfOK;P>#Ajnz?58LZggmIZM-6s)}yJN}@V>#X1%%~AcOkGTAQ)H!th~zS3x>q73ca'
    'N+RCjjf}iWm!}Z5S$GwNTnE!0wT=r&n5452FpRFj@}_qxFoo<9vQl52#l4u-Jei<6#~aX6rF#+Wqg52&qR}m1=`w'
    '0k&&oLr+0!v}>gM1lf9ys#o_{0s8)t0mIxkZ2w5l_elTI9@Nk9G3U%@?dgn~x?BykYdS+*qTGXRr`WtsDTB71;^v'
    'hoE|Li8ZJtDPDR4kJ-eAFz9xNgb^i355Eb!CAHdXWjlgvFXk_@SgzDka_bhN>O>jzXV<TD5{MT3QWdZA~qk(7(1L'
    '%LU{iTKf=yIUkjSem&%)=*O%A+|SPLr})bY?Bl-E|L&wn!rmWC7>K{P~Ux!*HGW1FSL=#VutO}Ct~CbI>vTNq~)6'
    'Fa)G3mp<PU$Wf(zCP(q6BCD+hXkZOC$ZGn{O&as@dXE&;tX?$_wwb`M*nOum)4l-;rIp&a{&rlC(x-l#=kgcNI)C'
    '$ln=#WRsbyS)jOc!E105U9?juG3a(p)5mWiF?%%)5=Y9a2ghJ=a>O@BJ5Ip>zz}`;QT`QTKKtq)DDhDJ-R<4Mtl('
    'pt`!8BE#+s3#VhmY}mb>v!|TOhVV4$w%GcCR2y{<u~@o>o{BUGOboVmww_xhFQ|01!B{&2)crd_J(Mn_9@hAgNoe'
    'MpEFyk>P!Bhd8R~mSh8~hnhGBb0GS_8>P(6bXdfL;b?`hd&LM%G5VW$EOOuHz}R4d{<N#x|!>WOwNUC+>J5sD!ep'
    '~$cZMP?MC=pwm~B4NSSSl0(Dq^ze%^@zieA(KN4i(q8bY;vfbq9>k$4JD_15XbtUjlUz=!Ku3|rcDur*iMHHMHOw'
    'x`j7T-tENJI!^6-=g6bKz;UV*g{YOUo1WqxQ0GxTGog28OE>}a?l^a-GqTGY+RoT2wEkj65hTYq#r9MVdLWK3f2B'
    '+9O9g2VS;JQ%Xr82|<78$lnCDQ^Hw?L{n#mTod(FEu{bo<1{xlsJ0ht-98ykZz);|y55B4cK=ZqEzp0UeD{A7u!!'
    'Q3i&MGBC4IhIX#5HN;(+b}pDWLAwvNK?cXhqG}s@3R2&uhDi05J*hO=1_z4`5d?i|`YVVER?ND<Vrr|sSNn_gaLs'
    '=OQO4?EBMm-gefTaj#Hx)nEaZTf-LO7G4X{F}Kt-0KHvCkmW=m1qsn8~=>=R2z8^*-?U{I|fDp;{W94z{q`GKis)'
    'kYdpdA2=mO|{eBLiKgMN(iO^u;H7)F;xJX*LE+P{`W1@-|H(>LUaY-BI%zRek#<!w6oH(c1;yWc#62eY)7txlUo7'
    '$M(1z_8@|DII%h%1`VID=;|o~ywMY=7k1wo{E0w^yl2=#PsCQwTe>bmG%i$X>?Q5q*yQ#jpt~%*x!zhD!2Cw7qQ@'
    'esFWA(6c25kRt-!>a(XeUK0)0t$!Nk<zzxPD;u9NpINkcFrXK^3dI5Os5EG#5#YHqUY?4Fo@GXV)NIWDl|b_fvok'
    'ba}=0t8W;pV11*-sO|J<%39PNxjw_)s#gpZs>q;&k8M`(JL;gr7F0DiE|-&pCgn0;6k7xm^g>!$Yt$h?CN~>|3Rh'
    'y=CKK`Pgj0g#{%E^5csl+j;Etp>n=?qPRs&Hb%V^KZ9&Q$H#Ze|3BFmh7Y?p4|aG6uD$nI|>``9WbkuIujB!{kUK'
    '=4#NU3C}grnO@`SgSycb&+Mspzhd{7|G`Orzkyop0pK3g)5RRsX?f6WkwG9bK`ozOld2M3Rh&}*vEES_uY^fa(x2'
    't;|TKl6j-&nW5>aAZZrfHtZL4Ujx<y*k}+*Z@54A}+9|;5c{kt;=GI|}H+-tNb=!b_67Rz>zt>5q>OP%AFpGm?J{'
    '?svd~HFs+xxiaHaB`9twgsW92c4JXb>t~)g%!ed8k|@4;6078KdovF>;UZebgLfvK}%(?_-%Fd|w%i>?7HO+Q>dO'
    '(ir&2KyuA|T?>olY&L+$Muqs8IGfM2g_VPvJcj~UchPvvRp#%18=OUVcX{?L84qU<c^VhPVj2;T@unQQaXb$EI2`'
    '%DGqUYChJUCXOhS7U`J*Tqv0yZz!Ptgg)}<476q97^J2bIlI*HGI|NZ{~y??vh'
)
EXPECTED_JSON_SHA256='8c8880641b8e3bad5715ac10dd62b6bcabcdcd4fb609144d0297530603948259'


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
        with (args.export/'timing_spec_v0_2.json').open('x') as f: json.dump(packet['spec'],f,indent=2)
        with (args.export/'Thiri_v0_2.json').open('x') as f: json.dump(part,f,indent=2)
        print('Exported inspection data only. Final vocal recording is NOT authorized.')


if __name__=='__main__': main()
