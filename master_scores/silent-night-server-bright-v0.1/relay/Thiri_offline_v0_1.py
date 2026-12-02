"""SELF-CONTAINED DRAFT HANDOFF: Thiri — v0.1, NOT APPROVED FOR FINAL VOCALS.
Run with Python 3.10+; standard library only. No downloads or GitHub access.
Default: print brief. --show-notes: print complete part. --export NEW_DIRECTORY:
write exact approved lyrics, timing specification and this performer's grid.
"""
from pathlib import Path
import argparse, base64, hashlib, json, zlib

PAYLOAD=(
    'c-q~a?{eEXlE7bu<@+*|k{uERLDH%Fkj=mG)x?={GP8BJv!$Xa%Hl>6y(ATncWbKl9qyiRpX3@KMFC)26eLSB=R;'
    'yq;vevbMxz@*H~x8cm*kTypC|d*<=K~Mnx|)jvu{aWq}c+#u`itSaUM-d_;!@1$%LQv!`01|_3wZEpY`_U_4_Z@='
    'XXE8KY#P-`pfI9>vwOhpKd<A{rSz8t54U~pKh++y|=!>O@3Y6WV7VbinB$TN3$}!uzt$3yR1mYRuq@ZXlCWn;ug;'
    'M;Qsqx|NDUstdCc3uPo1lBj&@|vm`1Ke*GlP=kRw9r7kaiU3@O1a#>tj(cN91eS_Q09`ZD{zBw26D=W&yUFXT7eE'
    'Btbcv&X%yX<9|&eO&1%jCB^xP^87=}U7l-0y8>Ewa+elf^j6tx39oqJ7KaXjWL0JeynPG%c*VDE^w1{2h`a$-gDm'
    'L$=JV6fU{r*DXq`cvzIvq)7jf<Z#pKU8C8h^~Rb<f6MZL#a;#jYn+uO6#4JVC@+)zKV94UZuOaZ-(Oho#p6d&ZWX'
    'iazOc&d*M)Wsk*;y=?_XJyYzF5-ITH)saF)g?lqQ<r%@XT2PsaoCdJ()#l30R=b-PT8qA4ZZdz{Qtkb#Fwiv|PRw'
    'yhujF|g*@A{$tQo{!*$KfU>Ajq?ZV&#!-Z1vj+v4A3N#NfMWZmE~3p&;1IweD@pF?(D(x1E264P4Z}-6xK`2Vf2E'
    '3Q6x~MWB&BdRT%+TW{r~DbWvEr>SrsPSVcNZ7IE@2&X$YvJY8H^zhr5gSVajhUszG|mTo}d&Tz+HK#UVBTNFtN0#'
    'bbqZx95w_~5xdt4{p1NUGbHyjleBQBvL~$-?4IAt_#2<$cx^280h_SUCvMdA2P1qXq2+m!GS}7)k}@$*XrcAA#JC'
    'U-4h-0#?5zzs0j<0hlkW*Rxq&$^nSleKLc;@T4MJM2oWc75*QCJc<TTSo393f>?@2rnwarMS8n{Ix8M#vuFgbe-B'
    '~^vT|X4Ns~e}xOA~hL<!;f$*+smnXjz7w2Y@#Jmqbq0P!u-aRQ>z+=`cT4zf_pqhe4ui@PM^;&-3r<634G%SD_<B'
    '`6H*u9kDa{rTO^Ily~meg668{A*eQ!?#yIoc}GIo|nt%?3MMy>zniWa(cc<pd{~pIZyKQhhG=pC0y_<Xk+D+OX#X'
    'Bg*8p`1jHM@Jpc0Z&Gr9WSbv5xSjAm3n?X(ROQ0a)U3fjb&f`n#%DRP0oh1Y7>dG4BSp;pGf4+jsgEt2zQ06<3q-'
    '2&sI}y)~IBR$vXw~C~MKlLx5-*d%uM5#`793NVFJtk(WmeO(K&Om=7Kr`=v}rVhhHoViJOi#uWX&*pfWlpah-Y~Y'
    'bv>??%fOm0=WzF0M7SVu;f`n7g1;PZQrY4gTn~>0mGI@uXSmIqX;kuefB9d);9-=&^)dY8<$tIY6~6$AHA#7OLp%'
    'MDmOm^<pmIS(3;wo?gnx>1QL5xOUc<#57e@H-chCz^*Ox18D`Y|_)K&57j$*(oUJ?T+YMkT?E+0@4KS7W13v>*B{'
    '&e&9>iUEAT?F!8)o#_gzQ2UlUp2o)dOIx#mQbqD2y<}=_kb&)umEa4ux8n90s1gW?tnV{e!)AJCA5(Tcyx6ow4XG'
    'Omnqi^x1bH-79WHlKvm|T+Dk6&)-=kY9Y0u;>Wt6gmhk;Jy-iDi45A(<kNzNDZga8UN1()@UM>Crp{StX(-gGL{W'
    'LB49X|2%L3vKf><%g&sAS9ADR0A|&#mGsG-0@pP;^2G#@RTLi=L;2D4}QoNXfD9w<!4AJc;Je1f#D)pWK3UCPK?D'
    '7gf36gNm%XL+Dm`f5SC&40Q@`%=J|aZ!+ga_z0p{wP~)XpbXHZjxAm@_wdWKI_U-k4Js3Ad7kA$;Pa$hf&^{)4T='
    'F)3AF$C?DC(F*er#x4&Y0W!Jj^Te*L5M>H5e27RC#gLQtkD2-V9~hX=*3P)GL>s92Ed@e(Atwhy8i+!4$OxLw_i!'
    '|^;Rh3y0#2Y;SuzQY`J<k=<V9Stu-G9Pj^u>j3}cInjL6w6WhaF_71z4<sK6s{g8lV~|BhgBCpth@E$=x%;?>Due'
    'xl^>`#I1~N&a30;AUH;{tXC?H#XP4s1aNe*gllY=_A^xP_2dkSn4sl8APCgB)S8JCLxgW8A|LfpPblbyp!Rrb-SO'
    '7r=XP^>?)q_0fi>u?+L+bwe>~;yg(lA@h9)`lIs84_!{KX!GyayjRAvZ1tRnHF3N*B<#!bR2j>0-!%!vzyiw8`&)'
    'D}%-`tZWf@o60tU!Y^~7zlL>353kRy6sY4$Oonptd|y}(aI+{~->WK*5XNLEL*vD*-)Lok)b<CISD38Du$V@~V;~'
    'Tt(2e79;K$*}_nnb#$1(h&b}$L;QRI)JWW<8ega%{V4g!}>+)+%DvG35tj_D*mYi<e6emI(CBe-c2B(6v8@nl2@@'
    'm=2ue98hi+qGlc^}{G~*kqJ=>x;Rala_F)ACH3ACZ6MtS;WYQ`7{n}-w8e9j$LQuBy`Nc_=8J@!8{aw+OV>rp~Vg'
    '(ZjvVBx&{VkIoNklCwVahQt2dZeuBzb+2X^x6yq#jaswX9@gG*LwyrC+^|?}8e-dhoYqb|Y)!xk58a-HFKsUXuHQ'
    '$>k2L~iCURV~K_MWS**U;@llmD3H@c-+)gmOR!2B%IztCnE$Si~mmh0vC@lkwt3)0=S>Qo9<J=CQ!zcp+~8dgY3Y'
    '9%?f@iI>8lXcP*ZehsJ0NAQ{W1M#E_e(iN~U){E_gbu6jvg+u;4$Y%+S{ng(%Ml3p`8b<LDew8=4Y|3NjUTM<WKi'
    'D=jsN0BWe;Dyc+u4Xh?m&d<?=H+J6(QKSGUX0d8Ffg{3rE&wtS(k&X}LGO?S-C>*$b0$<Z$P(O<Mz+VY(``swPmx'
    '9h3-xm)zrqT(OztvCKEUh(|=od0PYXJMssX97+HPlyvtzNMl)aRU^L*P`7GUx=nHIrrj4R<6Q%nVk!(yYlme7sGA'
    '$hoqDpeNa|+z>4=rMLbRBk?5K`%!q2lLyUcV5+esU@2=mzyRqJ1U4w1$%cnQ5fBejEj0~!9{lhJX)d<KV)`Ds%v~'
    '7e(`Y!Ha{046er>?!uO3X`3^oQKn90)hGaXooSYoC8OPI#RU1=8U>9jDM?dES79&_7ipH0|H~zphnzt;u82gF-2O'
    'zJBxR`u)|-$68m)gCnAQfU7EJRvXiSLM7bMDTFQa6|RH3ff&^Fpc*uo!BCyl7(uFy!A+a`o?J%G)YI2iNOjDhQuL'
    '>;9wR@Rx>YSyY#1F>H@`f4$E$25n8TDm_M0<v3fqyshc7>K3E|B^eCCb5J|2pS6)z%;3LzHI6;vOpJESqU8TgP1u'
    'TXHqptkB-5QBM@ZwsXidH<Xj<q$Xz*G~s`7W(8_)cT?Bt;;kKhMRPlEz9b<%{(i95>LNvOs?1|JnP2LPo6a=1ZYK'
    'i#dCcmaMlLUMxKJ-nkR4kEuJ+yg=b}P8t^14Pl@2pM4>=WET1Y)T|BqoS@B!*3>a<mtl7ytz1sG#dD;!nH;?gjRi'
    '2_pUjwZ=cnzr21+)NtKTBFn2PcMFL0m%(UDkrS0w_aegc=GdRiT1Ku|`@MOBzzrOD$Rflz_5!t6#xWfKt29Ko6%z'
    'D}ZaD4!F^6qO{%anQz+9dn(ay`xAYJYP9Aj0d?%QB3;2#Mp0Z-Maop5l{2(vT02J?RQEKhbnlj5bCki-cH3V;RKP'
    'O3|6rd;1E9{s3XlpdXn7Ddak&aSVs}-Wr`l-_K^%$I)8rBasv|*~YI}=T8)+H7uV=G$ovjZx7-?ji`ckUPvyZM|h'
    '~`K*By1ZM0pdvnj2Z&fEZ?+P^K3qEFwy#fGgK`Khazfag-*s9s%m8moSNaw#}n5;#pq&p2T06S$_b!ST~T<5;Ts}'
    'q$Fa>UU(zzv`1tIas&uqLPxnGlJ<arWyr6AZH2hSk9y5fh*=l0ETe8-q!xdKASFC|%R`9N<jn!-06^=uU3=7gSEK'
    '1d`sOA$iuHKGZFZKhwzr9v*l)(CkA>1%j!J3)E&k^h)?X`xF3e6*Ji_O=KW}gII78^fBxh5c3#d&QD!y%4Q#knn;'
    'O-!V%D^5P#V7IyEipD*<qNym#SdkInhM<a79RuD1t7f@9WQ#S_^}z<)tsh9WF<>X8h@=u^6j+#jW=P%60ii9-H`j'
    'DT$e8N>io1d+Q)K}{HADo}bx5zN9&VhihPb9mY^QA!Hvm<tlp0c{okMNLRI#zP!HE?>%}|CKAfmeBr$P-)MOCwj<'
    '5YsWTJF*9YaCt!JOS1~lT~h}wXueXtWw*wtI|w28RH&cJBNl(fVHA1V?|~!8iFcTY8ztpRjkn(X|*D$+kNYUq&nL'
    '41tA`yRVgxm;dr*GRt;379OJ%J51>`|HUMgdGSm=h{wsbeR1)+V>OsA>6&n>;?aHYY5Ne9T1=byv=4zfEkyik<9;'
    'cK+jKghTX|(0FeMlttqFUzI?X*#2^+J!XUe*%6`U07}X!xm6U1A7T^V!xAcZS;C37!C{Hhn=nWZ_OjPemG-%Beo$'
    'zLZV2dL3@JFWd)7^|a+X#KT-+7GRQU<_go6dm&@o1MG8@R!{SViHCKC4D*G3v#yY~9E?;_s_CNJU!&$jHYWh8cWn'
    '$=XV$P&f%>L$s<{@^NNWD|D)nx^q7SW~Y3s}g!~9_1$HX)=?WZ))VxH{{6`nnQhO)|ZH`qsJF&lsi)qqe#s+t|#K'
    '-`_`bJVB4Hi=0BB&M#Rry>nZ^=YUgohYuwWINA-?l9j@kM6Nm6lJWK8@wW@U=3~BZ>$IP*+R_84eL2ewF-2nnZxd'
    '?Hf@TOgg#PjAvQ%C21bi{ymnZCI;H;^nbJr63(wfbIQ|mMn&KL(Yhx3bAribI29(XP5(A^n=_k;dp9~aPa@Md@fv'
    'Stn{08WU$AD@++gJ);slx=jO=0igE7_j_s<!Y<O#QT>GE7QUN7!qizJCm==CR%G4|N-x?F3XE%@1}RWb(2Bs8Ds('
    '$;&OMY7X0);_g_V;ga?mp~Tchrh^)M3R7YmMXz}+pG`yruc=m{!`+s!*M}wTHAe|7MS?FHhALRI@QddN_Hn~aBdb'
    '|%TY#ln5Qa;U(XfW03N~baT(J9F!~|RSAtoPmi@0VkSAy3SbSzF$uJH)cB3#5OC$4AIBG?mI#LV1)^PX1GY@@<GZ'
    'B3u+d58*kku`n9Wk!DY^W(a0bJ&Ti7Tu!E=Cu$iT&dZt8{6B}ID(|^50q&$ZY~xl->_4GDyt;DumSof_Yt5^;c75'
    'rSK|aweO*d1{|$?lCsgs@wt@N-t_CxAHBLZPci?=?$e@@5M-?Mu8>&y@YA{1r<M>Q{-DU`oiHruH!qihHGQ73>_T'
    'e$6TNrK^-G&=84;pxC3t$V2IMC)Y+z^Q#Y8WbDnG!wJORxuYH9{?Zh++Zs4MP>IPyV=IpTO0?qU2W@1C>gkdeFT{'
    'q_er=#3|}E$kcxGIHe4s$<#jCFDDP#IhlmVj;&>Cgc4JVEOKw~sZ324xj#FmhYK925z0)F6%!3Um8r>!39@glBeG'
    '+X4r4jp+svpDN=zB1v_oXQglqf6km+9ej>sOlBu)U9>53SOrfnE1V2z?_$(|{CdZktMNLq?T(z;kAt!orX`~09DP'
    '_62bvD8OK#9S=W)^(U^_rFK#qaJBhUmFag0hTk;K?cKI;+ksJJ#+LNRj=-^0s?K-Gz}2<t)Zx*^;rMW9@5Wf2&vd'
    'udrG6GE>}a?HKid=QLYIQKcjh^QU+J`Gd8bAAxH`&p6Gd9anjKS>urau9Y>#%t{F=CY;7cKPs2}zYLd5yAZd`MOD'
    'S#7`e1|Y)(50DK?$jYsTdbY+9PJ|%#gZz(w=)cXV3khyF1(^5z_IYI-0@|F<>pI6jMMRF-TcSkW5G-ue)StNQWDg'
    'b}wX=Xcn>OBGbeTK^3dXG%>+)A@M}{5?1N3z2LQ9SY2(F*rUk8$%deUl{w51t7c`0od?!ftBnXAP1!^CN!fGsg+4'
    'V$87yWQGh_j!%UsfTum?5Xut-6d(RTJqPmetGsNa>nQk<e(<1wt_keO50cZf-+*v^IYX<ccb+8!cexfuuSv!e&>*'
    'Zd@)3>hJA*r`A%H3UjFxZS%T?R2_N0F-IN!yXp;)v!~6hDJ_zJ6jLm9%fCn*(|2pAU?dL?ys};=r7MlR=v7d^p_j'
    'hLEph1Zse`zsP09AY%PMUdad>wF#@aE#2n)jfbGsOaRN=?Yq?N7A9LUWBo~Ssn2iy&lOfgHLrEzYl`l5<apsBUPJ'
    'vc;<FNR;hN6PjD87y$36bvQb$-?MTisq<A4~x~V$KV(X$>p_&kbEudDViJOW73I4eE0=210F8gW1S()P|n2EskxQ'
    's#YyxS!@X>`Nd*~xNgVTH6O=0zA+#Tdab@dLctq`Dp*4M4)%}^9K|wLQ`>DPv#puSl|Z|a*@{z?YaC>eX7f0;458'
    '7eW;-p?FPXF?rP?R4+v6}!H^Gj+O0#AtLq(=E8h#2?$81WYofavU+rn;8yEXR-kZKbej39n-Lr+C&<`=iqBFVl+^'
    'Lc|UY@TT51VD-A7c+wR#SJ?ZsF`2fPKd;JLY49%t&cX?!To@$`NYh{x<Lo=i77Gb1`X38xjhBy>RlQZ0ot%rf%>L'
    'WYMu^>_OpM|!#^2CvdmB{{F9O(Fr;dn4yhCBHt{Z}psFRA5u@I1sz{QVYF|?$s>bP%Xdiohs?B3E4@m&i&{L5Hru'
    'tON+rzi#mWIOkX5HPhLObN`VMh;kVXeK3v8YUn?p{o7yWdz3>Z@UKmtui>%U9FmI2qrSv!mLWHcQIzJ$;c`QmXCh'
    '+hqeI>5%w_;nGU?=4gXgVV=8(IY(D9`o6x*M`kc7wzDtw%w{lmPKMMopxO*33y`H}4LcR6y7X*wG9<ERG9<EdGNc'
    'ng4Yb8)4BdX(W0;hxK`xuq_K-c3A(7paA)SJ%7Usf2WD1jF8&Hct4l}CzL@1LTlOdgeX{gO!`Zh8Z)ZkN?`ZhIL%'
    'Cm238L~%e8Dp?}8*Md539N$zWHby_uq^01*uzCA`}z*NzJrZ~VO#K0ZH34m3+xlv!`SMN%9OJ8O3+5m#Mnbe#SzV'
    'h_6d>;rFooM25QtI*pt}9?C^WW?Vk#%hA2}-lA$yJRjSO$=YDQf510ta*SAsjU2L8W+ecXh$e2;x)6HN#*xRt?Cj'
    'rGm=^J(mP&JgkBfAXQGZ7NmIT6wcpz5*oKDOC6#bW8Hy509SP@lrhFi(VZ3aXm(=2OhTz_$Aqaa?9ppTx~z&wa1B'
    '8ll9LVN)0(Vt;tHGKJBRR)*}IR)*}6R_6Gdo7Eg8us#wx)G$=QIv(je*aNy5`nJ(N7EteD+eUk8K>Z&K?EY?shlR'
    '|0uHPPZ_w^9`faee2Tyf$Q<r)W>)NdZAl!2N|>bv_T?QwU`F2P5xkE>;BgfdfPjeCPnWooj<{n;@+T--pQ@AVlFW'
    'UYjU?e!_bxXhUDlL*P(F=dCbobGLA)CeV}E~d08vQk1sa+xvRD-n{rM^=dwfOU06jD^xR3>C0iDD4(t_sH4PE3K-'
    'B(FRx;t%rrtdPduEK0l}jRI7SeY(SCmFb@l}^%yhl{`W|P)FZ7*wZX6e+cmPGryw=jHPU^8Y&}QStNW_}egDXSVe'
    'T8Yf28Mor2l9S>Sy?vbLO-5bVf~Gt_IpQogq$9uEDlbY#yhSLEBDo^GXyKNrdz^PolXLIG`MFu;54!77+*friuX;'
    '_~~JrDtduQ<{lSGhEzshCC6Jj+F-%;1F9DC8HAXk!9qU0&@<Rb%0<#4-7C{X{AkeKEs`TF&D<Yrs40#R+ncW;C}U'
    '-|Ns1X4Nr*H};31L{P>wgK?>@+DsPEAi+Q?)v!}jPCF>(eSV>>0%a?NzPK+?<5E~d{ijG!hcA;tERYv?IRwY}uFK'
    '+1IISWeor8&%9SzBuvP>`>oKF2rI78Mc`mb4bu<sE0J&7#11GR?%&01!xv@$Rp)CDoqcj3$Yyl85T^(h;3A9E|SA'
    'Cms42g-A3CEDJ71cYc16G{tK~CI)?52$B5aedpi-*B+sN2meSD%qpcrMU0qI*VRwdw(=lQ;?B34VQ%+?=c$#!uZ2'
    'ds0jk<?eEL}rSMH&Pq23tE@&#jUdR65#VtQ`UB{+*y6N*7WOYy8M0G;>WB5kEhuha1QY^}QoQ56LIPu)QOh>oP;A'
    'o<Rsb?P=5Zv}`gV7M<9zQ-KDiU6f|36>**<a`I~Ri*_ts&(LZSiXj%E$gl`SW)z|5BDs$uVZqi|*9R-4tfxrzh{K'
    'Q}lS2%PU}V&6a;Tl6C!T^0C8vB4$NHd+za!bfsk<wtO%a9IPKOOe6>Z4+kM?k@rb2zg!_Y^9>KV4-A@hj+M@IVuP'
    'BE4MoOz_38@Q$}S3}s98(5s8T!Y0dHjh)w;2RCQw^K`fjHHAJ>w^tWv3WWa|LDPWp&qaphL}@~1uQaVHbvA<ER}p'
    ')6HS2LL$^<CoD1ayNJHHv4l$RQVJ<PFwjol@C6;IRcS5?&g7;G})qP@YGt~y4%G5LJ58Jt=9`;1qxnANFJhizthw'
    'tZ!07WL-sy#xDfa?1>q|#g)94s~j5cH|#uOP};9n2&4v0l=5P32S{YnKBvcEkD%MRkQxfr>1dZ1|~A&6Z5IlS@rf'
    '*>{tUHjLf$q2pgcRIp-$4Oo;i^UVeu+S#R2c~&@WO$pQ9Le)kY9GehK0bs)nfn%xwv_wevvWa@%GEu$0LM23304|'
    'cIsNttV4GcRg$JUlGC=S~cao5<6TnGDs-FuK>g;4>E4KrXna<d?0{RVqbKNyP=7Ku!BKX`>)sRY)QWVt#=y$ai;x'
    '_P8p4l`f4ox1C$dgr?8q@xYquz9Ab<L{@sf+%D4uz7cEpK9N>14FF(%D!|aS#Z+P23MmWSUpF#H9W+BYY3`XRsU^'
    's3NIH);Wf{4DO~|SYG;8UU1SfjPxVuPZTWH7zUmD_6|8TxXtJHgOIb6yBiCoRtMZDWLKT@U_OVUXeMg-w-h!&;9p'
    '`c~%cNZ9i(-of@4b*#=IPdPfK0+Q2o<ixwoN9C+li3`$^FrGZ$xzb&8i(qZ#Lf`F+~kTl`Nw@CwsWrq7_G(Y=|t!'
    '@v+^ceZ%EAy&}86k?douZA4n5wvimVx&gsc#&p$PsGHV~?O?3}G1f&kAcMMNPhupS=SiaU==r=>6cw&WR-Xo;%9R'
    ';8<j;-k0W*57C@Nf$ygoj*Be?H|#E|O~cppcQ*Qda$W%h9#EH^|$P{FF^hUiF_<RY29cJw}sb9<cvtezhNzQNo&E'
    'J1{??qI(S*eCHm4D(Q(gsSe-IRvvfur2IG5-T&R-QLGVx4F>^X(hT1;kd|zM}tt|swOk&$d}|I`I2x;&KPZXER1`'
    '6@1y1@ll71RdLPSZ;QPv8WFN^M)JFEPk;cGB29j&$>snYWXR`s^HY&u+#MykFEvy{W<T(_;x{JnRt}=iB>)<T9yU'
    'Vk0$#^(>$kVtO7So7$j5p=bjpK3P$KlBLosn(FG5n!+FbVBZ<d33c#DdX;24fp~S(i@SQB0Dt@6g1K=_Ee;{rCR|'
    '`B5OV'
)
EXPECTED_JSON_SHA256='263f75d73b57f0aa1dd635668804a601bf45c57b1575a46e718d21f4fc34e374'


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
        with (args.export/'Thiri_v0_1.json').open('x') as f: json.dump(part,f,indent=2)
        print('Exported inspection data only. Final vocal recording is NOT authorized.')


if __name__=='__main__': main()
