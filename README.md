# Akermanova redukcija baznih jednakosnih formula na SAT

Program ispituje zadovoljivost baznih jednakosnih formula sa neinterpretiranim funkcijskim
simbolima (teorija EUF) tako što ih Akermanovom redukcijom i iskaznim kodiranjem svodi na SAT,
poziva rešavač MiniSat i iz zadovoljavajuće valuacije rekonstruiše model polazne formule.
Teorijska osnova, dokaz očuvanja zadovoljivosti i merenja nalaze se u priloženom radu
[`ar_seminarski.pdf`](ar_seminarski.pdf).

Ulazna formula je proizvoljna iskazna kombinacija jednakosti između baznih termova, bez
promenljivih, kvantifikatora i dodatnih predikatskih simbola. Postupak se odvija u dva
matematička koraka: eliminacija funkcijskih primena uz uslove kongruentnosti, a zatim kodiranje
preostalih jednakosti iskaznim slovima uz uslove tranzitivnosti i Cajtinovu transformaciju.

## Zahtevi

- Python 3.10 ili noviji.
- `python-sat` (uvozi se kao `pysat`) za podrazumevani rešavač `Minisat22`. Verzija je zakačena
  u [`requirements.txt`](requirements.txt).
- Opciono `z3-solver`, isključivo za jedan kontrolni test; naveden je u
  [`requirements-dev.txt`](requirements-dev.txt).
- Opciono zaseban izvršni fajl `minisat`, ako se koristi `--backend minisat`.

Za samo generisanje KNF (`--cnf-only`) nije potreban nijedan rešavač.

## Instalacija

Iz korenog direktorijuma projekta, u kojem se nalazi `ackermann_sat.py`:

```sh
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

Na sistemima na kojima se Python 3 pokreće komandom `python3`, u svim komandama koje slede
`python` treba zameniti sa `python3`.

## Pokretanje

Nezadovoljiva formula:

```sh
python ackermann_sat.py "a = b & f(a) != f(b)"
```

Očekivan ispis se završava redom `REZULTAT: UNSAT`.

Zadovoljiva formula, uz prikaz rekonstruisanog modela:

```sh
python ackermann_sat.py "a != b & f(a) = f(b)" --model
```

Ispis sadrži `REZULTAT: SAT`, domen, interpretacije konstanti i tabelu funkcije `f`. Konkretni
brojevi elemenata domena zavise od valuacije koju vrati rešavač; invarijantna su svojstva
jednakosti i tačnost polazne formule u dobijenom modelu.

Ulaz iz UTF-8 datoteke i izvoz svih međukoraka:

```sh
python ackermann_sat.py --file examples/02_zadovoljiva.txt \
    --show-steps --model --dimacs formula.cnf --json rezultat.json
```

Vođeni primer sa pet uzastopnih poziva (parsiranje, redukcija, KNF, rešavanje, model) nalazi se
u skripti [`prati_primer.py`](prati_primer.py):

```sh
python prati_primer.py
```

## Opcije komandne linije

Tačno jedan ulaz mora biti zadat: formula kao pozicioni argument ili `--file`.

| Opcija | Značenje |
| --- | --- |
| `formula` | Formula navedena između navodnika. |
| `-f`, `--file PUTANJA` | UTF-8 datoteka sa formulom; `-` označava standardni ulaz. |
| `--backend {pysat,minisat}` | Rešavač: PySAT `Minisat22` (podrazumevano) ili zaseban izvršni fajl. |
| `--minisat PUTANJA` | Putanja do izvršnog fajla MiniSat, uz `--backend minisat`. |
| `--dimacs PUTANJA` | Zapis generisane KNF u formatu DIMACS. |
| `--json PUTANJA` | Zapis koraka, KNF, statistike i rezultata u formatu JSON. |
| `--show-steps` | Prikaz svih međukoraka redukcije i konačne KNF. |
| `--model` | Prikaz rekonstruisanog modela za odgovor SAT. |
| `--cnf-only` | Samo generisanje KNF, bez poziva rešavača. |

Izlazni kodovi: `0` za uspešno donetu odluku SAT ili UNSAT i za `--cnf-only`, `2` za grešku
(sintaksna greška, greška rešavača, ulazno-izlazna greška, prekoračenje dubine rekurzije),
`3` za ishod UNKNOWN i `130` za korisnički prekid. Sam ishod SAT ili UNSAT čita se iz reda
`REZULTAT` ili iz polja `result.status` u JSON izveštaju.

Opcija `--show-steps` prikazuje oznake podtermova, formulu `PHI_FLAT`, uslove `C`, njihovo
iskazno kodiranje, sve klauze tranzitivnosti, Cajtinova pomoćna slova i konačnu KNF. Formula
`PSI` iz rada je konjunkcija prikazanih `ENC(PHI_FLAT)`, `ENC(C)` i `TR`.

## Ulazni jezik

Imena poput `x` i `y` u ovom jeziku označavaju konstante, a ne promenljive. Različita imena ne
moraju označavati različite elemente domena; i `0` i `1` su neinterpretirane konstante, pa je
formula `0=1` zadovoljiva.

| Značenje | Osnovni zapis | Dodatni zapisi |
| --- | --- | --- |
| Jednakost | `a = b` | `a == b` |
| Različitost | `a != b` | `a ≠ b` |
| Negacija | `!F` | `~F`, `¬F`, `not F` |
| Konjunkcija | `F & G` | `F && G`, `F ∧ G`, `F and G` |
| Disjunkcija | `F \| G` | `F \|\| G`, `F ∨ G`, `F or G` |
| Implikacija | `F -> G` | `F => G`, `F → G` |
| Ekvivalencija | `F <-> G` | `F <=> G`, `F ↔ G` |
| Logičke konstante | `true`, `false` | `⊤`, `⊥` |

Prioritet veznika, od najvišeg ka najnižem: negacija, konjunkcija, disjunkcija, implikacija,
ekvivalencija. Jednakost i različitost obrazuju atome. Implikacija je desno asocijativna, pa
`A -> B -> C` znači `A -> (B -> C)`; ostali binarni veznici grupišu se sleva nadesno. Zagrade
menjaju grupisanje.

Termovi imaju oblik `a`, `f(a)`, `h(f(a), b)`. Identifikatori sadrže slova, cifre i donju crtu i
ne počinju cifrom, osim kada je ceo identifikator niz cifara. Rezervisane reči `and`, `or`,
`not`, `true` i `false` nisu nazivi simbola i kod njih se ne razlikuju mala i velika slova; kod
ostalih naziva razlika se poštuje. Svaki simbol ima jednu arnost u celoj formuli, pa ulaz
`f(a)=f(a,b)` daje sintaksnu grešku. Zapis `c()` tretira se kao konstanta `c`.

Zagrade grupišu formule, a argumenti funkcija navode se uz ime funkcije. Samostalno grupisanje
termova, kao `(a)=b`, nije deo ove sintakse. Jednakosti se ne ulančavaju: umesto `a=b=c` piše se
`a=b & b=c`. Znak `#` započinje komentar do kraja reda, prelomi redova ponašaju se kao razmaci, a
ceo ulaz predstavlja jednu formulu.

U komandnoj liniji formulu treba navesti između navodnika, jer su `&`, `|`, `<` i `>` specijalni
znaci komandne ljuske. Za Unicode zapise i duže formule jednostavnija je UTF-8 datoteka.

## Struktura projekta

| Korak | Moduli | Sadržaj |
| --- | --- | --- |
| 1. Sintaksa | [`termi.py`](akerman/jezik/termi.py), [`formule.py`](akerman/jezik/formule.py) | Čvorovi sintaksnog stabla: `Term`, `Equal`, `Negation`, `Binary`, `Truth`, `Variable`. |
| 2. Parsiranje | [`lekser.py`](akerman/jezik/lekser.py), [`parser.py`](akerman/jezik/parser.py), [`greske.py`](akerman/jezik/greske.py) | Tekst u tokene, tokeni u formulu, prijava sintaksnih grešaka sa položajem. |
| 3. Akermanova redukcija | [`podtermi.py`](akerman/redukcija/podtermi.py), [`akerman.py`](akerman/redukcija/akerman.py), [`konzistentnost.py`](akerman/redukcija/konzistentnost.py) | Prikupljanje podtermova, sveže oznake, spljoštena formula i uslovi kongruentnosti. |
| 4. Iskazno kodiranje | [`kodiranje.py`](akerman/iskazna/kodiranje.py), [`knf.py`](akerman/iskazna/knf.py), [`cajtin.py`](akerman/iskazna/cajtin.py), [`tranzitivnost.py`](akerman/iskazna/tranzitivnost.py) | Slova za jednakosti, Cajtinova transformacija i tri grupe klauza u istoj KNF. |
| 5. Rešavanje | [`pysat_backend.py`](akerman/resavaci/pysat_backend.py), [`spoljni_minisat.py`](akerman/resavaci/spoljni_minisat.py), [`rezultat.py`](akerman/resavaci/rezultat.py) | Poziv rešavača i jedinstven oblik odgovora `SolverResult`. |
| 6. Model | [`rekonstrukcija.py`](akerman/model/rekonstrukcija.py), [`klase.py`](akerman/model/klase.py), [`interpretacija.py`](akerman/model/interpretacija.py) | Valuacija u klase, klase u domen i funkcijske tabele, provera polazne formule. |
| 7. Interfejs i ispis | [`cli.py`](akerman/cli.py), [`koraci.py`](akerman/izlaz/koraci.py), [`model.py`](akerman/izlaz/model.py), [`izvoz.py`](akerman/izlaz/izvoz.py) | Argumenti komandne linije, prikaz koraka i modela, DIMACS i JSON. |

Modul [`tok.py`](akerman/tok.py) povezuje dve matematičke redukcije u funkciju `reduce_formula`.
Modul [`api.py`](akerman/api.py) okuplja javna imena, pa uvoz oblika
`from ackermann_sat import parse_formula, reduce_formula` ostaje podržan. Ulazna skripta je
[`ackermann_sat.py`](ackermann_sat.py); moduli paketa `akerman/` uvoze se iz drugih modula, a ceo
program pokreće se iz korena projekta.

## Postupak

1. `collect_terms` prikuplja sve različite podtermove, uključujući unutrašnje argumente, od
   unutrašnjih ka spoljašnjim.
2. `ackermann_reduce` zadržava originalne konstante, a složenim termovima dodeljuje sveže
   konstante `__ack0`, `__ack1` i tako dalje, birane tako da se ne sudaraju sa postojećim
   imenima. Isti sintaksički podterm svuda dobija istu oznaku.
3. Za svaki par primena istog funkcijskog simbola dodaje se uslov kongruentnosti: jednakost
   odgovarajućih argumenata povlači jednakost rezultata. Kod višearnih simbola porede se svi
   argumenti redom.
4. `encode_to_cnf` uvodi po jedno iskazno slovo za svaki neuređeni par različitih oznaka.
   Jednakost oznake sa samom sobom zamenjuje se logičkom konstantom `true`, a simetričnost je
   ugrađena upotrebom neuređenih parova.
5. Za svaku neuređenu trojku `i < j < k` generišu se sva tri uslova tranzitivnosti:

   ```text
   (!e_ij | !e_jk | e_ik)
   (!e_ij | !e_ik | e_jk)
   (!e_ik | !e_jk | e_ij)
   ```

   To je ekvivalent pune konjunkcije uslova za sve uređene trojke, nakon uklanjanja tautologija i
   ponavljanja. Jedan uslov po neuređenoj trojci ne bi bio dovoljan.
6. Klasa `Tseitin` prevodi iskaznu strukturu `ENC(PHI_FLAT)` u klauze: za svaki binarni veznik
   uvodi se pomoćno slovo i klauze koje izražavaju njegovu ekvivalenciju sa potformulom, dok se
   negacija predstavlja promenom znaka literala. Jediničnom klauzom zahteva se tačnost korena.
7. Uslovi kongruentnosti i tranzitivnosti već imaju klauzalni oblik, pa se dodaju neposredno,
   bez pomoćnih slova. Dobijena KNF je ekvizadovoljiva sa formulom `PSI` iz rada.

Slova `p1`, `p2` i dalje u prikazu označavaju iskazna slova, a brojevi u datoteci DIMACS njihove
identifikatore; red `-1 2 0` predstavlja klauzu `!p1 | p2`. Prazna konjunkcija predstavlja `true`,
a prazna klauza `false`, i oba slučaja su obrađena.

## Rekonstrukcija modela

Za odgovor SAT program najpre proverava da vraćena valuacija zadovoljava svaku klauzu generisane
KNF. Zatim se oznake spajaju u klase ekvivalencije i proverava se da i tačne i netačne vrednosti
slova za jednakosti odgovaraju dobijenim klasama.

Domen modela čini skup klasa. Originalna konstanta tumači se klasom svoje oznake, a svaka
funkcijska primena iz ulaza određuje jedan red tabele vrednosti funkcije nad klasama argumenata;
pritom se proverava da dva propisa za iste argumente daju isti rezultat. Na svim ostalim torkama
funkcija uzima podrazumevanu vrednost, element domena sa rednim brojem `0`, pa je totalna. Na
kraju se polazni termovi rekurzivno izračunavaju u tom modelu i proverava se da je cela polazna
formula tačna. Provera se sprovodi za svaki odgovor SAT; opcija `--model` samo uključuje ispis.
Za formulu `true`, koja nema termova, koristi se jednočlan domen.

## Izlazni formati

Datoteka DIMACS počinje komentarima sa značenjem svakog slova, zatim sledi red `p cnf n m` sa
brojem promenljivih i klauza, pa po jedna klauza u redu, završena nulom.

JSON izveštaj sadrži polaznu formulu, pridruživanje podtermova oznakama, spljoštenu formulu,
uslove kongruentnosti i njihovo iskazno kodiranje, tabelu iskaznih slova, konačne klauze,
statistiku i, posle rešavanja, status i model. Polje `psi` predstavlja celu iskaznu formulu kao
konjunkciju svih formula iz polja `conjuncts` i svih klauza iz polja `transitivity_clauses`, pri
čemu svaka lista celih brojeva predstavlja jednu disjunkciju literala. Prazna lista znači da
dodatnih uslova nema. Ključevi koji odgovaraju identifikatorima iskaznih slova zapisani su kao
niske, u skladu sa formatom JSON.

## Zaseban MiniSat

Ako je MiniSat instaliran nezavisno i dostupan kao izvršni fajl:

```sh
python ackermann_sat.py "a=b & f(a)!=f(b)" --backend minisat
```

Puna putanja navodi se opcijom `--minisat`:

```sh
python ackermann_sat.py --file examples/02_zadovoljiva.txt \
    --backend minisat --minisat /putanja/do/minisat --model
```

Program pravi privremenu datoteku DIMACS, pokreće `minisat ulaz.cnf rezultat.txt` i čita ishod.
Standardni izlazni kodovi 10 i 20 označavaju SAT i UNSAT i ne tretiraju se kao greška. Ishod
`INDET` prevodi se u UNKNOWN; prekid, neispravan izlaz i neuspešno pokretanje ne proglašavaju se
za UNSAT. Nezavisno pokretanje nad izvezenom instancom:

```sh
minisat formula.cnf odgovor.txt
```

## Testiranje

```sh
python -m unittest -v
```

Testovi u [`test_ackermann_sat.py`](test_ackermann_sat.py) obuhvataju parser (prioritet i
asocijativnost veznika, identifikatore, komentare, Unicode, doslednost arnosti i neispravne
ulaze), iskazno kodiranje (sveže oznake za ponovljene podtermove, broj i sva tri smera klauza
tranzitivnosti, tablice istinitosti Cajtinovih kodiranja, logičke konstante, tautološke i prazne
klauze, povratni prolaz kroz DIMACS), rešavanje i rekonstrukciju modela, protokol spoljašnjeg
rešavača i komandnu liniju sa izvozima.

Ispravnost odluke proverava se na tri načina:

- **Poznati ishodi.** Za 22 formule sa unapred poznatim ishodom, među kojima su i svih šest
  primera iz direktorijuma [`examples`](examples), upoređuje se odgovor postupka sa očekivanim, a
  za svaki odgovor SAT proverava se da rekonstruisani model zadovoljava polaznu formulu.
- **Iscrpna pretraga particija.** Za 250 deterministički generisanih formula očekivani ishod
  određuje se nezavisnom iscrpnom pretragom particija skupa podtermova, uz proveru kongruentnosti
  funkcija i vrednosti same formule. Ta pretraga ne koristi ni Akermanovu redukciju ni SAT.
- **Kontrolni rešavač Z3.** Za 500 deterministički generisanih formula, uključujući ugnježdene i
  binarne funkcijske simbole, polazna formula prevodi se neposredno u teoriju neinterpretiranih
  funkcija rešavača Z3 (`DeclareSort`, `Function`) i njegov odgovor se upoređuje sa ishodom ovog
  postupka. Z3 dakle ne rešava generisanu KNF, već služi isključivo kao nezavisna kontrola, i
  nikada se ne poziva iz glavnog programa. Bez instaliranog paketa `z3-solver` taj jedan test se
  preskače:

  ```sh
  python -m pip install -r requirements-dev.txt
  python -m unittest -v
  ```

Očekivani ishodi za priložene primere zapisani su i u
[`examples/expected_results.json`](examples/expected_results.json).

## Korišćenje iz Pythona

```python
from ackermann_sat import parse_formula, reduce_formula, solve_pysat, reconstruct_model

encoding = reduce_formula(parse_formula("a != b & f(a) = f(b)"))
result = solve_pysat(encoding.cnf)
if result.status == "SAT":
    model = reconstruct_model(encoding, result.assignment)
    print(model.domain)
```

Klase sintaksnog stabla pretpostavljaju dobro formirane formule; proveru sintakse i doslednosti
arnosti sprovodi `parse_formula`. Statistika redukcije dostupna je kao `encoding.statistics()`.

## Ograničenja

Implementacija namerno prati dokaz iz rada, bez naknadnih optimizacija. Za `N` oznaka uvodi se
`N(N-1)/2` slova za jednakosti i `N(N-1)(N-2)/2` klauza tranzitivnosti, pa kubni rast ograničava
veličinu praktično obradivih primera. Klauze tranzitivnosti generišu se unapred, pre poziva
rešavaču, i onda kada bi za odluku bilo dovoljno nekoliko jednakosti; postepeno dodavanje tih
klauza razmatrano je u zaključku rada. Parser i obilasci stabla su rekurzivni, pa vrlo duboko
ugnježdene formule dostižu ograničenje dubine rekurzije u Pythonu. Opcija `--show-steps` na većim
formulama daje veoma dugačak ispis.

## Literatura

- Daniel Kroening, Ofer Strichman. *Decision Procedures: An Algorithmic Point of View*, drugo
  izdanje, Springer, 2016. [doi:10.1007/978-3-662-50497-0](https://doi.org/10.1007/978-3-662-50497-0)
- Randal E. Bryant, Steven German, Miroslav N. Velev. Processor Verification Using Efficient
  Reductions of the Logic of Uninterpreted Functions to Propositional Logic. *ACM Transactions on
  Computational Logic* 2(1), 2001. [doi:10.1145/371282.371364](https://doi.org/10.1145/371282.371364)
- PySAT, instalacija: <https://pysathq.github.io/installation/>
- PySAT, rešavači i klasa `Minisat22`: <https://pysathq.github.io/docs/html/api/solvers.html>
- MiniSat, komandni interfejs: <https://github.com/niklasso/minisat/blob/master/minisat/simp/Main.cc>
