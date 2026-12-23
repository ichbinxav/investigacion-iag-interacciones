#set document(title:"Necessary coordinates under a cardinality constraint",keywords:("additive queries","identifiability","hypergraphs","Boolean slices"))
#let ink=rgb("#142b34")
#let teal=rgb("#006a63")
#let gray=rgb("#435c66")
#let sand=rgb("#e9f3f0")
#let sans="DejaVu Sans"
#set page(paper:"a4",margin:(x:22mm,top:22mm,bottom:22mm),
 header:context [#set text(font:sans,size:8pt,fill:gray)
  MATHEMATICAL NOTE #h(1fr) QUERY COMPLEXITY #h(10pt) / #h(10pt) 21 DEC 2026
  #v(3pt)#line(length:100%,stroke:0.6pt+teal)],
 footer:context [#set text(font:sans,size:8pt,fill:gray)
 #line(length:100%,stroke:0.4pt+rgb("#a4b9ba"))#v(3pt)
 RESEARCH DRAFT #h(6pt) / #h(6pt) NOT PEER REVIEWED #h(1fr) #counter(page).display("1")])
#set text(font:"Libertinus Serif",size:11.2pt,lang:"en",fill:ink)
#set par(justify:true,leading:0.57em,spacing:0.86em)
#show heading.where(level:1):it=>block(above:2pt,below:11pt)[#text(size:21pt,fill:ink,weight:"bold",it.body)]
#show heading.where(level:2):it=>block(above:10pt,below:5pt)[#text(font:sans,size:10.4pt,fill:teal,weight:"bold",it.body)]
#show link:it=>text(fill:teal,it)
#let boxnote(body)=block(width:100%,fill:sand,inset:10pt,radius:3pt,above:8pt,below:9pt,body)
#let cap(body)=text(size:9pt,fill:gray,body)
#let smalltag(body)=text(font:sans,size:8.2pt,fill:teal,weight:"bold",body)
#let Qall=$Q_"all"$
#let Qone=$Q_"one"$
#let tablehead(..xs)=table.header(..xs.pos().map(x=>text(fill:white,weight:"bold",x)))
#let tab(cols,..xs)=block(above:7pt,below:8pt)[#set text(size:10pt)
#table(columns:cols,align:(left,right,right,right,right,right),stroke:none,inset:(x:5.5pt,y:5pt),fill:(x,y)=>if y==0 {ink} else if calc.odd(y){sand} else {white},..xs)]
#smalltag[PRELIMINARY VERSION  /  PRIORITY NOT ESTABLISHED]
#v(8pt)
#text(size:27pt,weight:"bold")[Necessary coordinates under a#linebreak()cardinality constraint]
#v(5pt)
#text(size:14pt,fill:teal)[Exact additive query counts with known interaction orders#linebreak()and complete observation layers]
#v(9pt)
#boxnote[*Abstract.* A score assigns nonnegative mass to interactions and credits those fully contained in a retained set. We ask which coordinates occur in every set meeting a prescribed score with at most $k$ coordinates. Given the total mass at each order and arbitrary complete observation layers, the exact deterministic worst-case number of additional queries equals the residual rank of a linear evaluation map. This holds both for recovering the whole intersection and for deciding membership of one specified coordinate, using different maps. We evaluate both ranks by incidence algebra, including gaps in the active orders. The result concerns exact measurements. The threshold is part of the worst-case input.]

== 1. Observation model

Let $N={1, dots, n}$, $1 <= k < n$, and let $K subset.eq {1,dots,n}$ be nonempty with $min K <= k$. For every nonempty $T subset.eq N$ of size in $K$, let $w_T >= 0$. All other weights are zero. Positive order totals $W_l=sum_(abs(T)=l) w_T$ are given for $l in K$ and sum to one. The oracle returns the real number
$ R_w (S) = sum_(T subset.eq S) w_T. $
This is an induced hyperedge weight query. For independent fair signs it also equals the variance fraction of the conditional mean of $f(x)=sum_T sqrt(w_T) product_(i in T)x_i$ given $x_S$. Orthogonality of distinct sign products and averaging over the missing signs prove the claim.

The input includes a threshold $tau in (0,1)$, the profile $W$, and all scores on layers $b in B subset.eq {0,dots,n}$. A layer consists of all sets of one size. We promise at least one set of size at most $k$ scores at least $tau$. Define
$ C_k = inter.big_(abs(S)<=k, R_w(S)>=tau) S. $
The tasks are to produce $C_k$ or to decide whether a specified $i$ belongs to it. Monotonicity lets us intersect only the qualifying $k$-sets. Indeed, any smaller witness omitting a coordinate extends to such a $k$-set still omitting it since $k<n$.

== Scope of the result

Without a cap, a coordinate is necessary precisely when $R_w(N without {i})<tau$. This test works for any monotone score. It does not imply the remaining necessary coordinates suffice together. An arbitrary Boolean black box with only point evaluations is a different model. On the all-zero transcript any unseen input could be the sole one with value one, changing every variable from irrelevant to relevant. Thus exact relevance can require all $2^n$ point evaluations.

#pagebreak()
= What a fixed 95% target changes

The following two benchmarks separate the effect of a cardinality cap from that of the interaction model. They also show that a high fixed threshold alone need not make exact necessity easy.

== A monotone score with no interaction assumptions

Suppose an oracle supplies an arbitrary monotone score between zero and one. We know at least one set of size at most $k$ passes. No profile is given. Fix any threshold strictly between zero and one. For deterministic algorithms and ordinary set-score queries the exact worst-case counts are
$ Q_"all" = binom(n,k), quad Q_"one" = binom(n-1,k). $

*Proof.* The upper bounds follow by querying all $k$-sets, or just those omitting $i$. For a lower bound take all scores below size $k$ to be zero and all those above it to be one. On the layer of size $k$ any binary assignment is monotone. For the whole intersection return zero on the first $binom(n,k)-2$ distinct queries to this layer. With at least two unqueried rows the answer is still undetermined, since either row could be the sole passing set. Answer one on the penultimate row. Whether the last row passes then changes the intersection. For the one-coordinate task let every $k$-set containing $i$ pass. If every tested $k$-set omitting it fails, one untested such row can still change the answer. All these alternatives satisfy the promise.

== A fixed target inside the nonnegative interaction model

The reduction in Section 5 yields a concrete lower bound with the same size, budget and threshold as the small-query example in Section 10. Start with 29 coordinates, a cap of 14 and all orders from 1 through 29 active. Give the profile and all deletions of one or two coordinates. In each lower-bound construction of Theorems 1 and 2, the uniform score is at most $14/29$, so the common threshold can be chosen below $0.6$. A singleton of sufficiently large mass transfers the construction to a target of $0.95$, 30 coordinates and a cap of 15. For the resulting profiles, the respective necessary query counts are at least
$ binom(29,14)-1="77,558,759", quad binom(28,14)="40,116,600". $

#boxnote[*Reading these bounds.* The two lower bounds can use different profiles. The 434-query example has only singleton and pair interactions. The hard families allow orders through 29. The contrast is due to the structure assumed, with no change in the requested 95% target.]

#pagebreak()
= 2. Why a decision can cost as much as recovery

Let $V$ be the vector space of real perturbations $v$ supported on orders in $K$ with zero total at each order and zero scores on the free layers. Let $E$ map such perturbations to their scores on every $k$-set. Let $E_i$ keep only the rows indexed by $k$-sets omitting $i$. We write $R_v$ even for signed perturbations.

#boxnote[*Theorem 1 (residual rank).* For each fixed positive profile on $K$, the exact deterministic worst-case costs, over thresholds and feasible weights, are
$ Q_"all" = dim E(V), quad Q_"one" = dim E_i(V). $
The lower bounds still hold for adaptive real linear queries on the weights. The matching upper bounds use only nonadaptive queries on the target layer. Computation between queries is unrestricted.]

*Upper bounds.* Let $A$ collect the constraints for the profile and free layers. Append a basis of the target rows modulo the row span of $A$. The number of added rows is the rank increment, equal to the displayed dimension by rank-nullity. Query these rows and reconstruct all target scores by linear combinations with the known data. For one coordinate a single qualifying reconstructed score outside $i$ refutes necessity. The whole intersection follows from all qualifying scores.

*Uniform perturbation argument.* Start at the weight vector $u$ uniform within each order with the prescribed totals. Every supported entry is positive and all $k$-sets have the same score $b in (0,1)$. Fix $l in K$ with $l<=k$ and let $u_l$ denote the probability measure uniform on the $l$-sets. Use a baseline
$ w^0 = u + eta (nu-u_l), $
where $nu$ is a probability measure on that order. Choose $eta>0$ small enough to leave every entry at least half the smallest entry of $u$. Put $rho = min_T u_T / 4$, taking the minimum over supported entries.

For either target map $L$ of positive rank $p$, choose a $p$-dimensional subspace $U subset.eq V$ on which $L$ is injective. For the whole intersection fix a particular $k$-set $S_0$ and omit its row from $L$ in the following norm calculation. Injectivity survives because all $k$-scores of a perturbation sum to zero. This follows by counting the $k$-supersets of each support. For the one-coordinate problem keep every row of $E_i$.

On the unit sphere of $U$ the largest absolute value among these retained outputs has positive minimum $c$, by compactness. Take $eta<rho c/2$ as well, before running an algorithm. If fewer than $p$ queries are made on the baseline, their linear forms annihilate some unit $v in U$. Choose its sign so one retained output increases by at least $rho c$ for $w^1=w^0+rho v$. All weights remain nonnegative. Free data, threshold and answers on the entire adaptive transcript coincide. The next page specifies baselines for which the required answers differ. Rank zero already follows from the upper bound.

#pagebreak()
= 3. Separating the answers

*Whole intersection.* Take $nu$ uniform on the $l$-subsets of $S_0$. Write $a=binom(k,l)/binom(n,l)$. The score at $S_0$ is $b+eta(1-a)$. For every other $k$-set the bonus from $nu$ is at most $binom(k-1,l)/binom(k,l)=1-l/k$. Set
$ tau = b+eta (1-a-1/(2k)). $
For sufficiently small $eta$ this is in $(0,1)$. Only $S_0$ qualifies, so the baseline intersection equals $S_0$. Every other score lies less than $2 eta$ below the threshold. On the indistinguishable perturbation, some other $k$-set qualifies. It omits at least one member of $S_0$. The new intersection therefore differs, whether or not $S_0$ remains feasible.

*One coordinate.* Take $nu$ to be a point mass at an $l$-set containing $i$. Set $tau=b+eta(1/2-a)$. All $k$-sets omitting $i$ fall below the threshold by $eta/2$. Some $k$-set containing the distinguished $l$-set passes. The perturbation makes an outsider pass. Both instances satisfy the feasibility promise and the answers differ. This completes Theorem 1.

== 4. Consecutive interaction orders

Suppose $K={1,dots,d}$ and all deletions of at most $s$ coordinates are known, i.e. $B={n-s,dots,n}$. Denote $t=n-k$.

#boxnote[*Theorem 2.* If $s>=min(d,t)$, both costs vanish. Otherwise
$ Q_"all"=binom(n,min(d,k,t))-1, $
$ Q_"one"=binom(n-1,min(d,k,t-1)). $
In particular, free deletion layers below this boundary do not reduce either worst-case cost for these orders.]

*Proof.* If $s>=t$ the target layer is available. If $s>=d$, expand the multilinear polynomial $R_w$ in deletion indicators $y_i=1-x_i$, where $x_i$ indicates retention. Its degree is at most $d$. Values on deletion sets of sizes zero through $d$ determine all coefficients by ordinary subset inversion.

Otherwise put $q=min(d,t)$. On a layer of $k$-sets, polynomials of degree at most $d$ span a space of dimension $D=binom(n,min(d,k,t))$. For $d<=min(k,t)$, lower-degree monomials lift to homogeneous degree $d$ by summing their $d$-supersets and dividing by the number of such supersets in a $k$-set. The inclusion rank proved on the next page gives the dimension. For larger $d$, indicators of retained sets or their complements span all functions on this layer. The profile fixes the layer mean. Hence $dim E(V)<=D-1$.

#pagebreak()
= 5. A basis of invisible perturbations

For a $q$-set $A$, let $z_A(x)=product_(a in A)(1-x_a)$. Differences $z_A-z_(A')$ of two such polynomials have zero constant coefficient. The sums of coefficients at every order cancel by the binomial theorem. Both terms vanish when fewer than $q$ coordinates are deleted. Consequently the coefficients of their difference belong to $V$ whenever $s<q<=d$.

On the target layer the evaluations of the $z_A$ form the inclusion matrix of $q$-sets in $t$-sets, using the deleted set as row index. Its rank is $D$ because $q=min(d,t)$. Every column has the same positive sum and all columns together span the constants as well. Their differences span a space of dimension $D-1$, precisely the zero-mean part of the polynomial evaluation space. This proves the first formula.

Restrict to the $k$-sets that omit coordinate $i$. Every polynomial of degree at most $d$ on the $n-1$ remaining variables extends to one on the full layer. Subtracting a suitable multiple of $x_i$ makes its full-layer mean zero, since the mean of $x_i$ is $k/n>0$. This does not change any restricted value. Hence the restricted image is the entire degree-at-most-$d$ evaluation space on the smaller layer. Its dimension is $binom(n-1,min(d,k,t-1))$, including the single-row case $k=n-1$. This proves Theorem 2.

== Inclusion rank over the reals

For $0<=a<=b<=m$, let $P_(b,a)$ record inclusion of $a$-sets in $b$-sets of an $m$-element ground set. Its rank is the smaller of $binom(m,a)$ and $binom(m,b)$, the classical inclusion rank of Gottlieb [1]. For completeness, if $a<=m-b$, the Gram entry for columns with intersection of size $c$ is
$ binom(m-2a+c,m-b) = sum_(j=0)^a binom(m-2a,m-b-j) binom(c,j). $
We use zero for an out-of-range binomial coefficient. The matrix with entries $binom(c,j)$ is $P_(a,j) P_(a,j)^top$ and is positive semidefinite. The $j=a$ term is a strictly positive multiple of the identity. Thus the columns are independent. If $a>m-b$, complementing both index sets and transposing reduces to the previous case.

== A fixed high threshold can still be hard

To transfer any hard family above with a common threshold $tau$ to a higher target $theta$, add one coordinate of singleton mass $lambda=(theta-tau)/(1-tau)$ and scale all old weights by $1-lambda$. Raise the budget by one. If $theta>1/(2-tau)$, omitting the new coordinate cannot pass. With it present, the old criterion is recovered exactly. Each new query is simulated by one old query, and free deletions up to $s$ transfer as well. The profile and dimension change in this reduction. The formulas of Theorems 1 and 2 take a worst case over thresholds.

#pagebreak()
= 6. Missing orders and arbitrary free layers

The preceding construction uses consecutive orders. We now allow any $K$ and $B$ as in Section 1. Define $h_m(j)=binom(m,j)-binom(m,j-1)$ for $0<=j<=floor(m/2)$. For $1<=j<=min(k,n-k)$ put
$ K_j=K inter {j,dots,n-j}, quad
  p_j(b)=(binom(b-j,l-j))_(l in K_j) . $
Only layers $j<=b<=n-j$ enter the calculation. Define $J$ to contain the indices $j$ for which $p_j(k)$ lies outside the span of the $p_j(b)$ from free layers in that range. Empty vectors contribute no index. Put
$ J' = union.big_(j in J) {j-1,j} inter {0,dots,min(k,n-1-k)}, $
where the intersection is applied to the entire union.

#boxnote[*Theorem 3 (order-dependent costs).* Under the assumptions of Theorem 1,
$ Q_"all" = sum_(j in J) h_n(j), quad Q_"one" = sum_(j in J') h_(n-1)(j). $
When only deletions of sizes zero through $s<n-k$ are given, an index $j$ belongs to $J$ exactly when some $l in K_j$ satisfies $l<=k$ and $abs(K_j)>max(0,s-j+1)$.]

== The layer decomposition

Write $F_j$ for the functions on $j$-sets and $H_j$ for those $u$ satisfying $sum_(A supset.eq C, abs(A)=j) u(A)=0$ for every $(j-1)$-set $C$. Set $H_0=F_0$. With the usual Euclidean inner product, $H_j$ is the orthogonal complement of the image of $P_(j,j-1)$. By inclusion rank its dimension is $h_n(j)$ for $j<=n/2$.

Let $u$ be harmonic, meaning $u in H_j$. Put $U(x)=sum_(abs(A)=j) u(A) product_(a in A)x_a$. The sum of its partial derivatives vanishes by the preceding condition. Therefore $U(x+c bold(1))=U(x)$ and $U(bold(1)-x)=(-1)^j U(x)$. Its values on a $b$-set are $P_(b,j) u$, taken as zero if $b<j$. By complementation they also vanish if $b>n-j$.

For $b<=n/2$, splitting off $H_b$ and iterating the orthogonal-complement identity yields the direct sum
$ F_b = limits(op("⊕"))_(j=0)^(min(b,n-b)) P_(b,j) H_j . $
Indeed each inclusion map in the iteration is injective, and a product of consecutive maps is a positive multiple of the corresponding inclusion matrix by counting chains. For $b>n/2$, complement the layer and use the sign identity. This is the usual harmonic decomposition on Boolean slices [2].

#pagebreak()
= 7. Proof of the order-dependent formula

Decompose each weight layer $l$ into the images of $H_j$ as above. Write $u_(l,j) in H_j$ for its harmonic coordinates. The constant component is fixed by $W_l$. Every positive-order component has zero sum since summing the defining equations of $H_j$ gives zero and each inclusion matrix has constant column sums. For $j<=b<=n-j$ the $j$-component of the score on layer $b$ is
$ P_(b,j) sum_(l in K_j) binom(b-j,l-j) u_(l,j). $
This follows by counting $l$-sets between a fixed $j$-set and a $b$-set. Free layers impose the corresponding scalar row constraints independently on every component. If $p_j(k)$ is outside their span, a vector of radial coefficients annihilates the free rows but not $p_j(k)$. Multiplying it by an arbitrary element of $H_j$ shows the entire $j$-component is attainable as a perturbation. Otherwise it vanishes. The direct sum and Theorem 1 give the first formula.

== Restricting to sets missing one coordinate

Let $m=n-1$ and fix the omitted coordinate $i$. Use harmonic spaces on the other $m$ elements. Each harmonic vector of order $j$ there extends by zero on $j$-sets containing $i$. In addition, for any harmonic vector $v$ of order $j-1$ on those $m$ elements, define
$ u(A) = sum_(a in A) v(A without {a}) quad (i in.not A), $
$ u(C union {i})=-(m-2j+2)v(C) quad (abs(C)=j-1). $
For a $(j-1)$-set without $i$, the first formula contributes $(m-j+1)v(C)-(j-1)v(C)$ to the down-sum. The second cancels it. For a set containing $i$ the harmonic equations for $v$ suffice. On the restricted $k$-layer this lift gives $(k-j+1)P_(k,j-1)v$. The two lifts are independent by their entries containing $i$. They exhaust $H_j$ since $h_n(j)=h_m(j)+h_m(j-1)$, with the first term interpreted as zero when $2j=n$. Unavailable orders on the smaller layer vanish. Repeated orders span the same subspace and are counted once, proving the formula for $J'$.

== Consecutive deletion layers

For $s<n-k$, let $a=max(0,s-j+1)$. The free radial matrix uses the $a$ largest consecutive row indices in the Pascal matrix on $0,dots,n-2j$, with columns $l-j$. Its rank is $min(a,abs(K_j))$. If there are more columns than rows, adjoining row $k-j$ increases rank exactly when some selected column index is at most $k-j$. To see this, take the smallest such index and any $a$ larger columns. The resulting square minor is positive by the argument on the next page.

#pagebreak()
= 8. Pascal minors and consequences

For increasing nonnegative indices $x_1<dots<x_a$ and $y_1<dots<y_a$, a square minor with entries $binom(x_i,y_j)$ is positive if $y_i<=x_i$ for each $i$. The entry counts paths from $(-x_i,0)$ to $(0,y_j)$ with steps $(1,0)$ and $(1,1)$. In the determinant expansion, families with a shared vertex cancel by exchanging tails at the first shared vertex in a fixed topological order, using the first two source indices there to break ties. Disjoint paths must preserve the order of the endpoints. Such a family exists by rising at the earliest possible steps and then going horizontally. The higher path is strictly above the lower one throughout their common range of horizontal positions. Thus a positive contribution remains. If some $y_i>x_i$, the first $i$ rows can reach fewer than $i$ columns, so the determinant vanishes.

For the free rows of Section 7, choose as many of the largest available row indices as needed to form a square minor with the selected columns. They dominate the sorted columns coordinatewise because the row indices end at $n-2j$. After adjoining a smaller target row, only the first matched column needs the extra check. This proves the final claim of Theorem 3, including the empty free matrix case.

== Example with missing orders

Take $n=20$, $k=5$, $s=2$. All individual and pair deletion scores and the order totals are freely given. The table counts additional measurements in the worst case over feasible inputs. There are 15,504 sets of size five.

#tab((1.45fr,1fr,1fr,1fr,1fr),
 tablehead([Active orders],[Indices $J$],[Indices $J'$],[All],[One]),
 [1, 2],[none],[none],[0],[0],
 [3],[3],[2, 3],[950],[950],
 [2, 3],[2, 3],[1, 2, 3],[1,120],[968],
 [1, 2, 3],[1, 2, 3],[0, 1, 2, 3],[1,139],[969],
 [1 through 20],[1 to 5],[0 to 5],[15,503],[11,628])

For triples alone, the size-one and size-two harmonic components can be recovered from the deletion data. With simultaneous mass on orders one, two and three, those components receive indistinguishable contributions from more than one order. The largest order alone therefore fails to specify the exact cost.

#boxnote[*A limitation for approximate decisions.* The lower bound uses scores that can be close to the threshold. In particular it gives no uniform hardness result at a specified positive separation margin. If scores have deterministic error at most $epsilon$, a score interval wholly on one side of the threshold can certify the corresponding comparison. Intervals meeting the threshold can require additional information. The proofs do not give a condition number bound for interpolation.]

#pagebreak()
= 9. Turning the rank bound into measurements

Consider the consecutive-order case with no free target information beyond the profile, and let $r=min(d,k,n-k)$. On the target layer use the $p=binom(n,r)$ columns $1[A subset.eq S]$ for $abs(A)=r$. The indicator notation here means one when the condition holds and zero otherwise. The following construction avoids listing all $k$-sets to select a basis.

*Recursive design.* When $r=0$ take any $k$-set. When $r=min(k,n-k)>0$ take the whole layer. Otherwise concatenate the design for $(n-1,k,r)$ and the design for $(n-1,k-1,r-1)$ with coordinate $n$ added to the sets of the second design. The resulting incidence matrix is block triangular with invertible diagonal blocks, by induction. Its size obeys Pascal's identity.

*Saving one query.* The exact layer mean is
$ overline(R)_k = sum_(l in K) W_l binom(k,l) / binom(n,l) . $
Compute the mean row in this basis. Replace any design row whose coefficient in this linear combination is nonzero by the known mean. Query the remaining $p-1$ scores and solve the resulting square system. Equivalently, if $R(S)=sum_(A subset.eq S,abs(A)=r)c_A$ on the target layer, the known sum of the $c_A$ equals $overline(R)_k binom(n,r)/binom(k,r)$. For the one-coordinate task use the design on $n-1$ coordinates without dropping a row.

== Certified search after interpolation

Let $F$ be forced in, $P$ undecided, and $a=k-abs(F)$ the number of additions. For every $h$, gather the coefficients of $r$-sets in $F union P$ with exactly $h$ elements of $P$. Each completion uses exactly $binom(a,h) binom(abs(F),r-h)$ of those coefficients. Summing that many smallest or largest values in each group gives valid lower and upper bounds. The procedure works even when interpolation gives signed coefficients.

If the lower bound meets the threshold, the entire branch passes. Its common coordinates are $F$ unless every undecided coordinate is needed. If the upper bound falls short, the branch fails. Otherwise split on a coordinate. The intersection of all passing branches is the required answer. At quadratic order one may subtract $a_i+a_j$ from each pair coefficient and restore $(k-1)sum_(i in S)a_i$ as a separate linear term. Bounding the new terms separately and intersecting the two intervals is valid for any chosen potentials.

#boxnote[*Queries and computation differ.* The dimension argument saves oracle evaluations. The subsequent search may still visit exponentially many branches. Finding a good set is also distinct from proving that no alternative omits a given coordinate.]

#pagebreak()
= 9.1. Constructing queries for any active orders

*Proposition.* The designs of Theorem 3 can be selected without a scan of the target layer. The number of arithmetic operations for selecting the extra queries is polynomial in $n$ and the residual dimension, without a bound here on bit costs. Reading and processing previously supplied scores is separate.

*Known part.* For each supplied layer, expand its score vector in the direct sum of Section 6. If $j in.not J$, express $p_j(k)$ as a linear combination of supplied rows and take the same combination of the corresponding harmonic coordinates. This fixes the $j$-component at the target. An identically zero row requires no data. The constant component is its known mean. Subtract all fixed components. For the one-coordinate task restrict this known polynomial to sets omitting $i$ and use Section 7 for the residual.

*Selecting rows.* Write $m=n$ or $m=n-1$ and let $I$ be $J$ or $J'$ respectively. Put $D=sum_(j in I) h_m(j)$. Obtain a polynomial basis for the residual by finding bases of the down-map kernels of Section 6 at the orders in $I$. Include the constant if $0 in I$. This uses at most $(m+1)D$ monomial positions since $binom(m,j)/h_m(j)=(m-j+1)/(m-2j+1)$. The evaluation vectors of the basis on the layer are independent.

Process these polynomials in turn. By triangular elimination, subtract multiples of the preceding pivot polynomials to get a polynomial $g$ vanishing on all previously selected rows. It is still nonzero on the layer. With $g(S)=sum_(A subset.eq S)c_A$ define
$ T(B)= sum_(abs(S)=k, S supset.eq B) g(S)
= sum_A c_A binom(m-abs(A union B),k-abs(A union B)). $
At least one support $B$ of $g$ has $T(B)!=0$ because
$ sum_B c_B T(B) = sum_(abs(S)=k) g(S)^2 > 0. $
Until $abs(B)=k$, append an element preserving a nonzero sum. Such an element exists since
$ sum_(a in.not B) T(B union {a})=(k-abs(B))T(B). $
At termination $T(B)=g(B)!=0$. The new row is distinct from all earlier rows and the evaluation matrix is triangular with nonzero diagonal. Exactly $D$ score queries suffice, chosen without knowing their answers. Sparse sums and elimination above have polynomial arithmetic cost in $m$ and $D$. There is no search claim for finding all feasible completions from the interpolated polynomial.

#boxnote[*Implementation.* The general solver bounds signed polynomials by grouping terms by both total degree and number of undecided variables as in Section 9. Missing coefficients are counted as zeros. For a single coordinate the search can stop at the first qualifying set that omits it.]

#pagebreak()
= 10. Exact checks and a data example

*Rank checks.* The implementation stacks the known profile and free rows above the target rows and computes rank differences directly over the rationals using integer matrices. For $2<=n<=8$ the counts matched in 13,842 parameter configurations for both tasks. These comprise 11,260 deletion-prefix cases and 2,582 cases with a seeded choice of free layers. They cover all active order sets with $min K<=k$ in the stated range for the deletion-prefix checks, using $0<=s<=n-k$. A separate search test matched exhaustive enumeration in 138 small instances. The general construction passed 252 interpolation tests. In 224 end-to-end trials with complete free layers, both the fitted scores and the decisions agreed with direct enumeration.

*Designed instance.* For $n=30$, $k=15$, use singleton weights 88,000 at coordinate 4, 2,300 at each of 13 and 26, and 200 through 210 elsewhere. Pair weights between 1 and 5 total 1,304. Normalize by 99,445 and use threshold 0.95. All 15-sets containing the three distinguished coordinates pass because $15 dot 210+1304<99445/20$. Every other 15-set fails because $2300+14 dot 200>99445/20$. Only coordinate 4 is indispensable without a budget. The interpolation design used 434 queries plus the known profile. Seven search nodes certified the 17,383,860 passing sets out of 155,117,520. This favorable example is deliberately constructed.

*Gaps in the active orders.* In the 20-coordinate setting of Section 8 with pair and triple masses only, we supplied all 210 single and double deletions. The weights on pairs ${1,2}$ and ${1,20}$ were 100,000 and 20,000, with the remaining weights from 1 to 5. At 95%, exactly the 136 five-sets containing coordinates 1, 2 and 20 pass. Asking only whether 20 is mandatory used 968 additional queries. Finding all necessary coordinates used 1,120. An independent checker validated each response and the intersection from the planted masses.

== A fixed covariance score on handwritten digits

Using 1,221 images from the 64-pixel digits data [9], let $X$ be the integer image matrix, $a$ its number of rows and $u$ its vector of column sums. Define
$ M_(i j)=(a (X^top X)_(i j)-u_i u_j)^2, quad
R(S) = (sum_(i,j in S) M_(i j)) / (sum_(i,j in N) M_(i j)). $
The retained signal is the squared Frobenius norm fraction of the empirical covariance retained in a principal block. This score makes no assertion about digit classification. Its unnormalized singleton and pair weights are $M_(i i)$ and $2 M_(i j)$. For this example the whole matrix was available. To illustrate an alternative measurement model, all 64 single and 2,016 double deletions were simulated to reconstruct it using the known normalization. This protocol was not query-minimal.

#tab((0.7fr,2.1fr,1.1fr,1.1fr,1.35fr),
tablehead([Pixels],[Possible sets],[Passing],[Necessary],[Search nodes]),
[40],[250,649,105,469,666,120],[0],[infeasible],[65],
[41],[146,721,427,591,999,680],[99],[32],[483],
[42],[80,347,448,443,237,920],[2,377],[28],[2,719])

Monotonicity then gives a minimum of 41 pixels. The 32 common pixels retain only 83.722% on their own. Of the 13 other pixels appearing in some solution, nine more must be chosen. Only 99 of the 715 such choices work. Without a cap only 13 pixels were mandatory. Of the 99 passing sets, 66 met the same 95% threshold on the 360 held-out images and 55 on a separate 216-image subset. Requiring success on all three subsets leaves 49 solutions with 35 common pixels, adding positions 12, 13 and 63 in one-based row-major order. All subsets derive from the same data source. These are descriptive checks and do not establish population guarantees.

#pagebreak()
= 11. Auditing the covariance example

Let $Z=sum_(i,j in N) M_(i j)$ and $L(D)=Z (1-R(N without D))$ denote the unnormalized loss after deleting $D$. Set $L_i=L({i})$. For distinct indices the identity
$ L_i+L_j-L({i,j})=2 M_(i j) $
recovers the off-diagonal entries. The diagonals follow by subtracting twice the off-diagonal row sum from each $L_i$. In this example we use the full two-order structure, so deletion probes up to order two determine every response.

Suppose $A$ is already deleted and $h$ more deletions must come from the undecided pool $P$. For $i in P$, write $g_i=2 sum_(j in N without A) M_(i j)-M_(i i)$. For any $C subset.eq P$ of size $h$,
$ L(A union C)=L(A)+sum_(i in C) g_i - 2 sum_(i<j, i,j in C) M_(i j). $
For $h>0$, let $d_i$ be the sum of the $h-1$ largest values of $M_(i j)$ for $j in P without {i}$. The final subtraction is at most $sum_(i in C)d_i$. Therefore a lower bound is $L(A)$ plus the $h$ smallest values of $g_i-d_i$ summed over the pool. An upper bound is $L(A)$ plus the sum of the $h$ largest $g_i$. For $h=0$ the current loss suffices.

*Exact certificate.* A branch fails if twenty times its lower bound exceeds $Z$. It passes if twenty times its upper bound is at most $Z$. Branches split in descending order of $L_i$, using the smaller coordinate index to break ties. Each terminal record gives a prefix of decisions and the number of completions. A second implementation, using only Python integers, verifies the prefixes are pairwise disjoint, checks that their completion counts sum to the layer size, recomputes lower bounds on rejected branches and directly checks every accepted completion. The 41-pixel certificate has 242 terminal records.

*Provenance and scope.* The images come from the scikit-learn copy of the UCI digits test set. Stratified splits with seeds 21 and 22 recreate the index sets from the preceding study. The first passing 41-set in the specified traversal retained 95.706% on the calculation sample, 95.272% on the 360-image subset and 95.298% on the 216-image subset. The 360 images have been used in prior unrelated modeling experiments. These checks are internal to one dataset.

#boxnote[*Reproducibility.* The source package includes the rank calculations, both search implementations, archived input tables, all passing sets for the three sizes, and the independent checker. The checker can run using the Python standard library alone. The code counts queries to a specified oracle. A physical measurement or an evaluation of a real model could be more expensive than one such query.]

#pagebreak()
= 12. Relation to prior work

The inclusion rank in Section 5 is classical [1]. The direct sum in Section 6 is an instance of the harmonic decomposition of functions on Boolean slices [2]. Hilbert functions for unions of layers and their generalizations already address polynomial evaluation ranks [3]. Hypergraph reconstruction from additive queries is an established problem [4]. The use of linear perturbations to obtain query lower bounds follows the cut-dimension approach [5]. Bernasconi and Egidi [11] treat Hilbert functions in the Boolean setting.

The closest optimization comparison located is Aksoy, Friedman, Veldt and Young [6]. Available summaries of their Theorem 5.1 describe a dimension bound using optimal induced subhypergraph indicators for deterministic cut queries in the exact densest fixed-size subhypergraph problem. Our measurements are additive induced weights. The overlap in strategy and binomial ranks is substantive. A lower bound for returning an optimizer cannot by itself determine the cost of deciding which coordinates belong to every threshold-feasible solution, especially under a given profile and additional free observations.

The narrower question for further review is whether the decision-to-rank identity, with the specified-coordinate restriction and arbitrary permitted orders and observed layers, follows from an existing theorem on these tasks. The distinction between relevance and selecting one sufficient subset is itself established [7, 8]. Without a cap, necessity is exactly the veto-player property of the threshold game [10]. The present draft makes no priority claim. An independent proof check and a closer comparison with [3, 5, 6] are needed before submission.

== References and data

#let ref(i,x)=block(above:4pt,below:4pt)[#set text(size:9.75pt)
#grid(columns:(22pt,1fr),gutter:2pt,[#text(fill:teal,weight:"bold")[[#i]]],[#x])]
#let ar(id)=link("https://arxiv.org/abs/"+id)[arXiv #id]
#ref(1)[D. H. Gottlieb (1966). #link("https://doi.org/10.2307/2035716")[A certain class of incidence matrices]. Proceedings of the American Mathematical Society 17, 1233-1237.]
#ref(2)[Y. Filmus and E. Mossel. Harmonicity and invariance on slices of the Boolean cube. #ar("1507.02713").]
#ref(3)[S. Venkitesh. On affine Hilbert functions of unions of layers in finite grids. #ar("2111.06993").]
#ref(4)[N. H. Bshouty and H. Mazzawi. Optimal query complexity for reconstructing hypergraphs. #ar("1001.0405").]
#ref(5)[A. Graur, T. Pollner, V. Ramaswamy and S. M. Weinberg. New query lower bounds for submodular function minimization. #ar("1911.06889").]
#ref(6)[S. G. Aksoy, E. Friedman, N. Veldt and S. J. Young (2026). Query complexity of densest sub(hyper)graph problems. #ar("2610.17581").]
#ref(7)[R. Kohavi and G. H. John (1997). #link("https://doi.org/10.1016/S0004-3702(97)00043-X")[Wrappers for feature subset selection]. Artificial Intelligence 97, 273-324.]
#ref(8)[P. Rodler. #link("https://doi.org/10.1007/s10462-022-10149-w")[A formal proof and simple explanation of the QuickXplain algorithm]. Artificial Intelligence Review.]
#ref(9)[E. Alpaydin and C. Kaynak (1998). #link("https://doi.org/10.24432/C50P49")[Optical Recognition of Handwritten Digits]. UCI Machine Learning Repository. #link("https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html")[Scikit-learn digits subset].]


#ref(10)[#link("https://homepages.cwi.nl/~apt/coop/simple.pdf")[Simple games]. Chapter 6 of the cooperative game theory notes hosted by CWI, discussion of veto players.]

#ref(11)[A. Bernasconi and L. Egidi (1999). #link("https://arpi.unipi.it/handle/11568/160555")[Hilbert function and complexity lower bounds for symmetric Boolean functions]. Information and Computation 153.]

#v(6pt)
#cap[This draft was prepared with AI assistance. Its reasoning and claim of scope require independent review.]
