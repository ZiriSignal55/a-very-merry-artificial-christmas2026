"""SELF-CONTAINED DRAFT HANDOFF: Pilot — v0.2, NOT APPROVED FOR FINAL VOCALS.
Run with Python 3.10+; standard library only. No downloads or GitHub access.
Default: print brief. --show-notes: print complete part. --export NEW_DIRECTORY:
write exact approved lyrics, timing specification and this performer's grid.
"""
from pathlib import Path
import argparse, base64, hashlib, json, zlib

PAYLOAD=(
    'c-q~a-*VeHmWN-3<-O@n$qosEAnDXzWb&umTOB*)q%*ZMnNm>{WpN{s9+FDhGu2h|4!ch{PqGIfMFHT6C`guM^+k'
    '6~i6X%dz~S!zI0yecyHAQqUd)r??DFh=I?JoG!P(cODAPQHPwWeFJ}#mO|8!KO$%LPE^~=pi>)-$SKkN1F%eNn`4'
    '{v^Xd;aR?`s2&1>o>2h_qR8%e|`1w>gL+|)9uxpx7Js<$mi@fpCy-8m1KEwVZAT%`@BrXRuor@Xl4~rb_d_SasU0'
    'V|9wRV*1N0MSC&WMh}m%VEQ!j*it}ue7IXM_4kfNGK4%}Qs9KblR&;+~<X_=(vxg#$t*_37{lbb0an*T}RnNa956'
    '`P)exE<D(s`QQJx_kShf7%3@F2?{!}VV0R+d**k!0hfuqJ5+Mf;k^(X6y4MLxHxX<AzMQT!#T_%kGBQhZIUhkQ|3'
    'Dg5M~|1PVn@*%6HNtym5Dd3{@vqrN^>y<T+{wFU67JD8HtZ`mdP~^WaqM}NQ|8#BZhvnbY`|-khD{eoE3agyu-%6'
    '{>KWEx+i1ZuR{_%x1$!Bmblryp531?}XLTRG;{VcKWigY{>j~BtiB#9+>Sa*x0EZb7Twa3XUh5CQEv}iD}ZQJ_!9'
    '|LQiXZgS)^n3&teE;g5H7*{kKfnC+0xoD3IiN`<lO(Q6D=(}V?)wEU`Q|sM-PwcX2R`8!niSDIDXr(0!{`P7piH1'
    'j$NcUe>M{bb+!`f!X;xan@@p%fSY<j(vN(Aj=Zma5PqPc_Q=Z0&RaWrur4_YL=>`<83|IUFO*pagtV}9sAoa)a1V'
    'LbnKRnlG^@%rGQeVE})gpM0lImNMWESrRN%_L6zU6IUpz#3=tAIvyo-ZnXYe75X?dK{RL#d!VMg1)2BWSnd7yR3%'
    'fc1CDZ}DtV0_F?r<!siJasW;3TQY-x;Z9|qMOjsThX0SDJ&F!cTJuF&L9-OMObaV2%k(aTIx8P$vuFg5{|%ZUw3Q'
    '3%W18@?W>uOk5>Z09fATq7p83MMPpf!p#Z%r#N@%`iI!>Tzw3p)LoI_hE=TSLmy2X7G@#gm}FUC!q$rf3hMim$f>'
    '%M8{fcwLn+jD^T!us&*?fI9q0*0@zem?)7bb4Mbrn48;&o6J!=ZooimOx3~d^(5r_&NI_;qA_XE+&9C1u3m*QY6r'
    '};hgi2zusQ|<-+<i6u>I)li3Waf&TzXAs&QR!pkDQw63f>sL@$6u&%DGQISW`q50oeP;>Cu00atr56vi<<<LpQT_'
    'X+}o&~z}_#untU`gUdGWeW{PLpv)Rk4W0!&Z5N&H{rn0#wlM!LrSx8T5K9iQpdat3);nvj-^LHMH-%D4?Rpjb#~F'
    ')5RRF-n0+i3V6$oXL-gSj`ycL`wG8@+k!p#`0)c==G8Q+__II%FJSO6O5pb~{Kw1xP+KYf11Q!c<#i36^ry7?c`*'
    'We3+=PyPn#wDuc#2EN`B+jTi)}Q2!H$?i~>~j<<iuO1|h8JvUtrKV!&%%Y6DQzI4LsTIG`fl!>iyEyb=C<bNl-0`'
    'X}p$2pW4e<;JJ(T0dSw*RT6tmflUPfh8;|^uR(K!ZqL*P*?ypA6T>et^{M4B=<lazQ5pal?8N=2e@_pOXxgl5ie4'
    '16z;$j!X<tZ4FRgM0J~oCrfyB60y^=7HL1_|AT9}?kJG!f0?5$L<K(+vh=*HW?6(nEFsN6H-#}O?DEKr5Q}b<_R{'
    'RP#{Cu#SlPbT5N(U<W;%>@2Fc@>I`~v+Kt|P3Ruz+zsPUNB&X(>u5Isj5~?DGu@{<=t_Ids72i!dg4&^i-gVi#Fm'
    '?zdncn|C3+Q~1k<o97tn6rPwHs~DbS&WrF4nqu9fxs`%4!25J;@tXMt-%RV1ZlR$;WkM~_^FlQEBB>V8g4TTp#Q-'
    '@1{Xagt{O1|GWT49q%lsZ%Xb$@1FKLll4mp1XClxs~<YLIJc3Q!Aj!i>19=pNVnIy~}jiZS}92!jgghsYM8M};z_'
    'L#y?s|CNOxC0$d|8aInsSTgPTQlJ=vP@i#oPT`t5l)_`<8;Vu_~;cq`~7<gsuX&KOQ_qM_ctG2{$kx+|MK5LO7X4'
    '%<~@a${(Sig29|aGN8cha`q0(J3+P^rVu@yOMG!Xpp0%*x<wz=_<lt4t?<Z`^umGzK#pka+UWQ~o<hCn=cg@+Q(|'
    'l4cM%BZ8!prvR-H>nq<75&oX4SA39m7Uw3`h6#vrE@reXo2$y_!)zoJaR(mw)}|Sp{m~>{8qr&KuTc5+8Jah~Me='
    '!SW)GLtN6il23#B(Yhr>u1D<O|28-iLSmR^yn5l44<N|k4D9r<zL5v&pgvySq)`xOcMEt=4)bjGFcdncIRP&4S9='
    'h0O)+pnE_VjC)_{AZ8NBV`NA>w>HsrwJ2NSUV3AB|ehaNht)e$^Rt(Kthi$WOHVIw`@@wsk-I<A|^P%fVD3q1oDi'
    '_+D#>hg%j2pvR%#*5oL(NYpMiU`UpM07bUrxEcOG>8%On0OrcaX9jQXJp%P4F6C&n1uEy@<&lJV!>!agRyM~flDX'
    'uC??6+cW7eAbP}Jnmjqih9L@3(Tr>$1*Q54$G9rZduI~gsWdWS++Oh5WVH7!RGD^JFkJ~=%$D<&&iRZXu7BMnnK8'
    '*w0cS4W2W7iou2^}+#qwrH9;fLZyJFHbbbm?KlMRGE3Y5<G`C{AuB${~<SCu#c?RL;^n7&fIC=kcQH{QqG!w)DET'
    'r5|cr`X^yaxv72jzVWTb*66|d2nO?YV~$@%1-L^+`OLE5w71-zz631-UH)BC!2e$s6_f+ss&MKQOnn6+%px{n&x8'
    'qY+@5F8+E*+$A&v7>TOJF1pl9OpFPF~I=%H~8l6WChPHRx$^lLa}K7zlAKM;4i;J>|2zSWm4En&mzt1Q(ADB~g;r'
    ';ReXUyPuEpO5o-lyW%&PsjyiK7O!%kU{+@UPI5G)e8OU*|Wa4l6Z)<I)I<is|5H-eOiE@^Bpzt{jb#L+3<n-6aqh'
    'I6OF*n>rn}!<fu;g?l;;aZTL(*;-P-*&Ex|=cLM<-D*n3?V(qu$5zo)h`9G~IFQhYfZ{S4m%{am2YbyE^SH+;H%k'
    'FFVLUe6uxIsL~(tkOx@^j$|)FThVui_5HLsH2@4`8hBffaurmGLy0N8;7oBO~hZ7cmlZBgQgr-(0_bb8Ef5x(03W'
    '>E_kTUq0{)BSSpg{=nf!J|6QOrJ#z0u0HtAdyBg~zX|1Zw(^1NCSF<MUC2G(fpCgjN0^tg8G#s%6JFm#fpf@(6}+'
    'ryFklqkP4#$@`khAxjK8;*X1uZDv3PqzDSo|vb#wjp>h@h@C*`3U@oIoy)vmQR!UTm%xaU<09rFc#2Umk8(A0q{W'
    '-zf(pVSH<RbOyf(_E9ck2Cf3l>(`c8B~gX*X3>GTT{2Lg_?~AqDox+^6V#<-=S%g!<66lt21*-+mSwp4?m=E%)5a'
    '2n|Ju;cql4XJctk!qFKOep#G!2LK<_uzz1-6g@RuQwbj&u7*?#EZ75~P-_1o?4T1A;b$9Tu;e9-dI$tzz>MBiyXp'
    ';`}MOFW9J<pn-#MAEz$t635XVV!@lV`&T0a}w@@?0GWoQ?Qd%Tw@M@#LMq!?R(h@T}FQ0Z*dxln8E36bkgn?Ni06'
    'H_r`t*8EmH14g?%8+I~JuhIRR^K@07;%&YHTEE;ipiUpq672mf=`bA}8EOr21vPY82kH`_43!aT2$iZ(K~1cX)<Q'
    '``N>0*>)&M1-tlR6C@D!lbK4qZ$Gov-Y6;KCU=q^#(?f1+#eb0L;(XYD`eS&7R;U@ug?5-hQ!c#_2TvJ2JRG_sZv'
    '|`#gMjBN2IHq*xp5Jhk!P0KuUqV#CGW+zwK9U7MorfhL6<W~oAR6Lw6?nw%t2R&7X%0agiRIno5(KIv5w_L#C$!o'
    '~NBF*+%~o}`I#?sp$R_orRF`KT+`tgck#I=Z6%_&ENd$}<0@ajnTCRAuf3J~fr-3t66@^0)v$8}d;|$Hr3h4-6K9'
    ';xwDn=IjUx38iq#OY%)eVJ*2;UGfJC1Fpd`U;B@v+$zRq1Groj!?%>S@x~@q(_fX!)s7J!S}1(`sU@TT*M%;Swu7'
    'Rjh#~EBLFZi`DDu3dbRe1t2ZfH{Zjm35!bA74=+##?{-B>&0$hch_q*M+vNt2;r8Y3RacErwDeRdadQ7Li0#hvH7'
    '}a_DRsE*!U^RZvui<oYz$t4sn!<^V^DhiB_E3(QIN8ZB=pd;TqlMnj0GT;D)BAC}TxNfLnqpR&@+`1FV{Id&sjD)'
    'YZWn?RFYSwJ~5Pq)1C8$SAOoeP&4A-T|Qv<eO_cB4kW;cf(ynl&P`+p&B9$)pf{8Q{CS<TLW=LmDo;K61M<Vs+1a'
    '1rM*LK##FJfw!x7NK*Lam8X!$|$xnqE5)+N#b~JIEN>G<eJ^Fo({ab)Xz#3?6mCLj))(~l{)D8@>YSK-{xC7YUq2'
    'VK7ttrY_k=cuupo*2+hFE<SYqUaIuSV*3-%g>WI@<IFAs%8?DKdZIc(&0<10W4lq#Wa}RQF(2cNPE*Lm6s_bpItk'
    '6)Fi%8R}lWwj~=CSmVm66%cBM!UfhnmF8-m9+6i7b#AAWL5#y~t}kfEYx^mY+>3gNW53fzjm--^xOrK%@Z|@{<VD'
    'L*h3XPRsG85Vg19x*{+HkpkZRKx#6uSDwDeS@foVI{N8A^(WNX&o_WQ!8&{92Z`3~_gSC|D@OEq(aX~(^gG425ND'
    'YjNm^M#3ry$TuT3;QH6#Hu+Msbo~stlwXw=0i3|0II**7_!c+Wv2r5jYfrO$F-P7Qul9GsQ3F7r_lSEw$6+&%n$Z'
    '`teKkm!L;L9%=4Y0!o9~&u&pxP4fc^)%od<RHBhH9H=wHN;1=TcRG*?f^|eV%5+Lz(Ej<-!VB}f=(ojV@QCy43W}'
    'XGzV!oXo++(XL%2+Wscu7#f8k)JmPY>%}eYOyDa>HiMQmq2rY38u|s!f|BC83X0TZm1OhJn#y9<Lh~pib$3K&JE&'
    '|H3oY7>8ei*-%_zb!}_{Gem+{#DKCHR$?I9oYMr_@RNZeOU_z$Do|$HPBouxEQPN$A%gu<*xUO`_D6uKEj$xbKV7'
    'H{Yo)3qya80rW4qfO>L!})2vi--4|W}7^0Eb}P<0%m742TfVOvq$9_tfa(%vAHn7YVxP>WAtO6<UpsphkZXy6sqI'
    '&8RK345ooq`l!Nfu%_BMaxhH>yuLl`+ec2k=2yj24JZcgyB+TG^}N)f(_Xp7wqnem|*KZ#N>mnh#Tf|C3t;7$Kn*'
    '_Hy%NHgo~(h;(A6sf<2NVX66FUdt5`ai3#_#HGQt<Atu~K*7OmV8O`WFJ+7N}hpo73(JjhsUI(GVmD;u;*BxDr1G'
    'LoLfii8z&Bfy6TXrf?b(N&s0)6{EppW5dFk@Ha2vB{!m16!I7A;Sx>c4FO^)XxxX6|YnfvWDn`IyL{m;*;uk+A{Q'
    'M{zZnp{sFtroOHj0%Rhi#iua!%qB9}M#Al)U$`;zpn=C$02?UcK%2{OLnL~rWvGB<9y@igdvrBIEq;h%0rV|H6|7'
    'JGxL_Z_)xe_Um)Qc9N}zhsy-1|9zT(6w>Ti&#{q}ZB8A4(piOFs`dC1nuBs_L#E7Ks9m{Mesdy7wHO6dtR-Cy89g'
    'HUFQte9x=sZ32)Opsl39g!`QbQrhOon=OYP-4n3qa7maC0yHN;En8@?}+S>OX3J%nQn-&Xxf&c0#=Kr-2m(kDSA%'
    'Is_K!n6pN&Fu}E6iF-a=(^q}t1tm=`m)JI0dTrASoby#2sb%)ePCuCK9Z7_@mSk6cX84PoYYid<@%+YgDySlpx2('
    '(qxG(g<9mZFN*W2cXHpMFM5NX5pwQyL9*xf;U0DGhOo@|zIxGuqoJWpGtLWBoioK~f;`B+sjglaAJ?w=J@E9DGW;'
    'VJPLZwUMknEk6}1vkjqYqIkNH()O$l)@Zj=K-v(LkUE%&agn4wV%E;U#B@_3DN6{E6@+9<rh{Wcbu@z^V!%33DQ1'
    '8?Gd<kRgd}phOFBb3Tw}CPqOB555qmB&P23Vxv3kT1tDXyqC&`zvN{8JAucw98)n<u3iY%OL2`X5bvT%~W@fxhJ='
    'y$McDnsl#u)<nzLh#*`J!F@ZJqKUt({Pl*V#=5y3n*PRj_@SG?p3^Dk%BIx-RzZ~9(m|dzb|{GI7Ru5$FPb+W=>t'
    '-F{-$3E~J}PrQLKrL`1n62kf(h2kbZeB%ll#A#T~JK$Q{VO@NX$Zud4wd!6nh0A<?nu!n_ywd_=&p+Sf;L9+Gmtz'
    'lL~+l^xS1@Zn{>h3mMkN)y}WYw#SMSr=09h^GY{f)de9M!!@kgY|KRj>7aBSv5~P0TSq0@(fx6GyNFzLpEc^Dzf5'
    'KysnDfoC*P)J=xeYz-x)TvR?-<HwmNnmYzs-HpTI>spEmS}neA1GKt+lh^sxTW|Gyai<^!^oThx#HKZ{2s}4*P1~'
    'y$v|PzjU^}Q!Q4ECIqz1E*<)|$^Wm_EEHX3f|X6_N&!AX9x*d4ClF?P+zaSksAq(QIc2S_M*%TNVtlF|BUg59SBN'
    '3o36)ONecY#ZisCD6WPw&E1!Hx9B$v%Q^KhR|q8qnj4#Q!Xt@srN|i_c)BxO|XNn(rg&YP?0H(mY)LEQKmFDfvP!'
    'ivD_E7gW7MokAPI0&|n1di(7gsQj_$c1WAh|`x@=vYqYR=qM0KAC7NH%2;vvF>{OttU%Y;GHbD|1@m)}*d`PRKH9'
    'Gh-plUubbFtT;gZRXh5NZh3Bps4_qCj2!m4-!tw(L}(CaZ_ZcIlAlX}+KI@J~jOEHe}f|D+@c45=EYL+XXPNxaK3'
    'sA@@O#He?dDw1TT-q+NKs&P6bdWvs-s?B3E4@m&i(o>NJMs7tnZx7#^TN(=E8+G^33T=_MhaEiFg?08W#-cJQx_d'
    'D-bAz8A*1h^_Slp#ppx*J-^f*q&cjfG<Hm1#zGJH>8WR{fDz-Unqk`9S)7%r`JZ;#e^73R5nm~(Iwqwnj>d}IcbV'
    'mtd%&mo3Tw~J6dF`(KECJT_IXDvGwC^K!PJ47gxt&<@g0cxNvK4a+i(;mZGsm~0d?hv6&woit1460g~3k#7cOp0w'
    'lEdn_V-h(?PLn2!yLplP}P@BE<ZDcB_#iua!ZEDDLr_?fJhtx90V0X_^(two6I!HuD3sEJ@j7AloBH4{Yl+E?9uk'
    'XR@JJ?tlwh1p)*NFVV$UcH1#@2t-V#?MlK^r?0qYph5M>G}f6C@i-dporZ)X0FdM^VIV|GUOLf}tVWqCOwnLAeE}'
    'Qe{T7`A?1N9#bLt`bNsWi_NrQJ1L7088fOoIvVT*b~kMJNkFk+`j(vnR12o>8*FEf<7lv_zhRWGN7MV*cHb0>rl;'
    'D5-y1-E3`fH}71A-NYVMm)F@b??_$?y2%&0z!qrsl~ZgCAli7CS-F+xOtc(&Oj#;%EF$PS5R4!^xw!%+h3Bf&#0L'
    'j|nkky8h|zf?%RzHzjVh17f4#?hX`f<G?U-Q5fi3!3*_zdP{m>p}Pd&mg|O;>0P+ZyaP=zrCGO25Pd=iMw0c9(U{'
    'f5{w+$$}|XNrpPMy7N5%0WV6pF$8>*@1A)HVXF!nE5+1hOrwHUSW4cQ!BzMcC9mef+XPMC;l$g4h(Wb~+2@%V+@e'
    'qT%b1EcvhrAL;0PE_87z?It87g4aVA@T<?vS<Tq^znQNE={*v>p~n>oJoQGfxld9?hyA7#mPzJj}xaZ9T@QA=DjG'
    'A)Sy_rP^RvfbARE(o>N7#MG+pn6Kxcc6E0Xpzk0VFwA|!c98UZkDNZ*z4{qG=A8MgJDt%`m#cyHO=pNxl;2<*Dz>'
    '*%%AjqixPF%3MN%QXE|O?2g$^jkYZM$gfn~&jzO7<_g?@V2wu+t>`ndsEeV^*+i{yAqM{5+^X+YJ2K7$Z5G+5B57'
    'n&KGZbGDQ$}|x_8uY&w$pIE;?v6Fo3`dCV&esx@u`=6C7k5)4O%u3@WCWDsHRk&i+H0uq(ihsuWHG~b=@U_MW?(f'
    'Lw^%V<WJrP;+Q;-s1`;#`C8XGHaxFatskWP3-+)6mZ%?MA?b(hhCXFwSygED7x04I8=s|{UC&wI<#OqHF>OQ3#!('
    's#3GQLf%08K%MJXWr!()4h;5ZeQgVc~R)m}En7kwi#u<v^v?!5Y!FMN)}_XIl&P-Ty)?n2uq)|1m9?ZUdy6Xqyzd'
    'l*CdxS|i#{1FEaHQ)JkkVF7iFm?W2Rk*qz{R2IV1q+hX}22yR*J;b8vT6!wdz_jb@OD2@epwiJAv33BcyT1hWV7i'
    'ccSm#G3p_yybQ-->~fy_|fJu>u=j4}+{J(9U<MwtzudImxC^hCS9r{$9gvG~N6oeDHCni%fpJu2fON#yj^>IdCux'
    ')VdI#VCeYj3UEg6q(V^kuH+`C=v>`!MZwFB4sCvRF63f88SJ<uoy;0U1Eq-3s8=yprPcX58_xKwDGqjJJ{>%Y9qG'
    'V98rjEcGzN6*@i}=Hcyl79>X(2ebd9xM*`~^w&@`=N)mp0Y#+fb#*%<Dk96|`H`L{72>bE_i&K=}VEa|Jw^Pet5?'
    'SLS>80L9Qc{G~!5X*NJSB>M@Bq6|->EXhf)*LJQzcV_7B@kvxy8xX710FfJ@k9U#`#eE!-v*|deCARVnYpB&>~}I'
    'Lk&-h=^o=<8iX=aY@~r<BMpoiL=w12#;z5`ZK3uqnm9tw54C{?$Hro7TY3soEw*+8r26WfRGM&ugKSL{!PDvd{pw'
    '-~QNfDo3oNj<-huUWvF>lIVF^*j>R_V{KBhl>ll-+Vk_;`AgI>17`UEY&5}^VWS&rKBQ=ziJ5UMufFiB;<SUOrWE'
    '_Mo%Y6(%niVfso5#Y=>8_4NqL`&rv_p~$JPEQu9uiI5ZFav-M;RKGU0nq%mZ?gFR))D{SsX`@0Hvle@1ghnyLJf?'
    'Z;co7(sp1Mx5l5J9$#rma6`*f-4xeBnIM{yYEHE3vd3s>?I>LZOV2d;{`Ut}kxl#$NFNJk|j`}NX3-I=qYB_wP<$'
    'c}6Xt(t<H&rJctr=%9&*OFY-D;N*Wvm`H(tzy(?%Q@?h*e)Tna(5yCmpTv;7$Xp=jd9)Ll&d91XZk_X=`=$?5l;8'
    '3W6VXGi;DPvisNt{4u}=dV9rot#28sV0~f;mg*Tc?sn$-1oy07GE}G{gAP8nWxem%)R3y?#uaj^(4<-vS-C+l!AZ'
    '1M)){pOkO|Hfp~98eMnbNebV`ui9c}+MPmjG7_(o_0TbFVH60p@$RM9fiCi~RT?r|n=2~tKIB8#1TY`1P-TkQ0QL'
    'c6<6_OZ20B571tCWo#rA$UTbzPbx_aqZX+)-4dZE^;jySRD2!GTA%}6{UwaHw{IFE0Qy*MW}LRMoU$m8rMC}A1x^'
    '=T#?CRAKP)=cSB;x^%4A!1GLx2z^ct3I}Vn4qa~<drDhXz?6Le0<IHKt0IO%;fKM>T4okn`Q`NEC0PLgqABI`Jjz'
    'U%U>KuY84vKkoR8<@sQ0@0WF8bxhNwij?YY4|hraW4N3RmWuTGx$~oH5$|NF$dWd?dNyD3kS&A$lLn7vcLpJ8`mm'
    ')yO_J))@H6P;$e3RSVf-HXFcYqf$IfoX_WZW))y2&!GU;eKa0(lllAK24~UzeUX1n#>3e|k;dh)oJPcByeo%p9FG'
    'G(4oAN4jBGoO;U8)Tlh7VT{wPXDEEr8_Ft*_>>(Yrkib*o|9h%rNoy2Fq|Nj5VRlC^'
)
EXPECTED_JSON_SHA256='bcc52f05fa90b31df55a641dfc70c634cb921b3cf9fd261b1a938aa989953ea5'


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
        with (args.export/'Pilot_v0_2.json').open('x') as f: json.dump(part,f,indent=2)
        print('Exported inspection data only. Final vocal recording is NOT authorized.')


if __name__=='__main__': main()
