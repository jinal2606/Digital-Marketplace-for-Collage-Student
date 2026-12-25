# ગૂજરાત વિદ્યાપીઠ, અમદાવાદ  
# GUJARAT VIDYAPITH, AHMEDABAD

**Department of Computer Science & Applications**  
**Bachelor of Computer Applications (BCA)**

---

## A PROJECT REPORT ON

| **COLLEGEMARKET – DIGITAL MARKETPLACE FOR COLLEGE STUDENTS** |
|---|
| **Developed Using:** Python (Flask), SQLite3, HTML5, CSS3, JavaScript, Bootstrap 5 & Jinja2 |
| **Platform Type:** Role-Based Secure Peer-to-Peer Campus E-Commerce & Evaluation Platform |

**Submitted in Partial Fulfillment of the Requirements for the Degree of**  
**Bachelor of Computer Applications (BCA)**

**SUBMITTED BY:**  
`[Student Name 1]` — Enrollment No.: `[Enrollment No. 1]`  
`[Student Name 2]` — Enrollment No.: `[Enrollment No. 2]` *(જો સિંગલ પ્રોજેક્ટ હોય તો આ લાઇન દૂર કરવી)*

**GUIDED BY:**  
`[Guide Name]`

---

<div style="page-break-after: always;"></div>

## સ્વીકૃતિ / આભારદર્શન (Acknowledgement)

કોઈપણ પ્રોજેક્ટની સફળતા માત્ર એક વ્યક્તિના પ્રયત્નોથી નહીં, પરંતુ અનેક વ્યક્તિઓના માર્ગદર્શન, સહકાર અને પ્રોત્સાહનથી શક્ય બને છે. **“CollegeMarket – Digital Marketplace for College Students”** નામનો આ પ્રોજેક્ટ સફળતાપૂર્વક પૂર્ણ કરવા બદલ અમે સૌનો હૃદયપૂર્વક આભાર માનીએ છીએ.

સૌપ્રથમ, અમે અમારા પ્રોજેક્ટ ગાઈડ **`[Guide Name]`** નો અત્યંત આભાર વ્યક્ત કરીએ છીએ, જેમણે પ્રોજેક્ટની શરૂઆતથી લઈને તેના અંતિમ અમલીકરણ અને ડોક્યુમેન્ટેશન સુધી સતત અમૂલ્ય માર્ગદર્શન, સૂચનો અને પ્રોત્સાહન પૂરું પાડ્યું. તેમની દેખરેખ અને સમયસરની મદદ વિના આ પ્રોજેક્ટને આ સ્વરૂપ આપવું શક્ય નહોતું.

અમે અમારી સંસ્થા **ગૂજરાત વિદ્યાપીઠ (Gujarat Vidyapith)** ના કોમ્પ્યુટર સાયન્સ વિભાગના વડાશ્રી તથા તમામ અધ્યાપકગણનો પણ આભાર માનીએ છીએ, જેમણે અભ્યાસ દરમિયાન ટેકનિકલ જ્ઞાન અને જરૂરી સુવિધાઓ પૂરી પાડી.

અંતે, અમે અમારા પરિવારજનો અને મિત્રોનો પણ હૃદયપૂર્વક આભાર માનીએ છીએ, જેમણે આ પ્રોજેક્ટના નિર્માણ દરમિયાન અમને સતત નૈતિક ટેકો અને સહકાર આપ્યો.

**આભાર સહ,**  
`[Student Name 1]` (BCA)  
`[Student Name 2]` (BCA)  
ગૂજરાત વિદ્યાપીઠ, અમદાવાદ

---

<div style="page-break-after: always;"></div>

## અનુક્રમણિકા (INDEX)

| SR. NO. | CONTENTS | PAGES |
|---|---|---|
| - | Title Page | Pg.1 |
| - | સ્વીકૃતિ / આભારદર્શન - ગુજરાતી | Pg.2 |
| - | અનુક્રમણિકા (Index) | Pg.3 |
| 1. | પરિયોજના પરિચય - ગુજરાતી | Pg.4 |
| 2. | ગૂજરાત વિદ્યાપીઠનો પરિચય - ગુજરાતી | Pg.5-6 |
| 3. | હાલની સિસ્ટમ (Existing System) | Pg.7 |
| 4. | હાલની સિસ્ટમની સમસ્યા (Problems in Existing System) - ગુજરાતી | Pg.8 |
| 5. | નવી સિસ્ટમની જરૂરિયાત - ગુજરાતી | Pg.9 |
| 6. | સૂચિત સિસ્ટમ – Proposed System (6.1 Objectives, 6.2 Scope, 6.3 Features & Modules, 6.4 H/W & S/W Environment, 6.5 DFD & UML, 6.6 ERD, 6.7 Data Dictionary) | Pg.10-22 |
| 7. | Screen Layout and User Manual | Pg.23-29 |
| 8. | Reports (Output Design) | Pg.30 |
| 9. | Test Cases | Pg.31-32 |
| 10. | Conclusion & Limitations of System | Pg.33 |
| 11. | Future Enhancement / Scope | Pg.34 |
| 12. | References / Bibliography & Glossary | Pg.35 |

---

<div style="page-break-after: always;"></div>

## 1. પરિયોજના પરિચય (Project Introduction)

આજના ડિજિટલ યુગમાં કૉલેજ અને યુનિવર્સિટીના વિદ્યાર્થીઓને તેમના અભ્યાસકાળ દરમિયાન દર સેમેસ્ટરે નવાં પાઠ્યપુસ્તકો, રેફરન્સ બુક્સ, સાયન્ટિફિક કેલ્ક્યુલેટર, એન્જિનિયરિંગ ડ્રોઇંગ કિટ (Mini Drafter), લેબોરેટરીના સાધનો (Multimeter, Arduino Kit, Lab Coat), સ્ટેશનરી, સ્પોર્ટ્સના સાધનો તથા કૉલેજ યુનિફોર્મ/હુડી જેવી વસ્તુઓની જરૂર પડે છે. મોટાભાગે આ વસ્તુઓ માત્ર એક કે બે સેમેસ્ટર પૂરતી જ ઉપયોગમાં આવે છે અને ત્યારબાદ સિનિયર વિદ્યાર્થીઓ પાસે વણવપરાયેલી પડી રહે છે, જ્યારે બીજી બાજુ જુનિયર વિદ્યાર્થીઓને તે જ વસ્તુઓ બજારમાંથી ઊંચી કિંમતે નવી ખરીદવી પડે છે. આ સમસ્યાનું નિરાકરણ લાવવા માટે **“CollegeMarket – Digital Marketplace for College Students”** તૈયાર કરવામાં આવી છે.

**CollegeMarket** એ એક વેબ-આધારિત Peer-to-Peer (P2P) ઓનલાઈન કેમ્પસ માર્કેટપ્લેસ સિસ્ટમ છે, જે **Python (Flask), SQLite3, HTML5, CSS3, JavaScript, Bootstrap 5 અને Jinja2** ટેકનોલોજીનો ઉપયોગ કરીને વિકસાવવામાં આવી છે. આ સિસ્ટમ એક જ કૉલેજ કેમ્પસના વિદ્યાર્થીઓને સુરક્ષિત રીતે શૈક્ષણિક અને કેમ્પસ જરૂરિયાતની વસ્તુઓ ખરીદવા (Buy Branch) અને વેચવા (Sell Branch) ની સુવિધા પૂરી પાડે છે.

**સિસ્ટમના મુખ્ય વપરાશકર્તાઓ (User Roles):**

1. **Guest / Visitor (મુલાકાતી):**
   હોમપેજ, એક્ટિવ કેમ્પસ બેનર્સ, ઓફર્સ, જાહેરાતો અને ઉપલબ્ધ પ્રોડક્ટ્સ જોઈ શકે છે; સર્ચ અને ફિલ્ટરનો ઉપયોગ કરી શકે છે તથા 6-અંકના Email OTP વેરિફિકેશન દ્વારા Student એકાઉન્ટ રજીસ્ટર કરી શકે છે.
2. **Student – Buyer & Seller (વિદ્યાર્થી):**
   એક જ પ્રમાણિત એકાઉન્ટ દ્વારા વસ્તુ **ખરીદી (Buy)** અને **વેચી (Sell)** બંને શકે છે. સેલર તરીકે વધુમાં વધુ 5 ફોટા સાથે પ્રોડક્ટ લિસ્ટ કરી શકે છે, પોતાની પ્રોડક્ટ્સ એડિટ/મેનેજ કરી શકે છે અને આવેલા ઓર્ડર્સનું સ્ટેટસ (`Confirmed` -> `In Progress` -> `Delivered`) અપડેટ કરી શકે છે. બાયર તરીકે વિશલિસ્ટ, કાર્ટ, માન્ય કેમ્પસ મીટઅપ પોઇન્ટ પસંદગી, Simulated Demo Payment (UPI, Card, Net Banking, Wallet), પ્રિન્ટેબલ ડિજિટલ રસીદ, લાઈવ ચેટ, વેરિફાઈડ રિવ્યુ અને શંકાસ્પદ લિસ્ટિંગ રિપોર્ટ કરવાની સુવિધા મેળવે છે.
3. **Campus Admin (એડમિન):**
   સમગ્ર સિસ્ટમનું સંચાલન કરે છે — યુઝર્સ (Active/Deactive/Role), ઓફિશિયલ અને ફીચર્ડ પ્રોડક્ટ્સ, કેટેગરી (આઈકોન/ઈમેજ), હોમપેજ બેનર્સ, ઓફર્સ અને જાહેરાતો, માન્ય કેમ્પસ મીટઅપ લોકેશન્સ, ઓર્ડર્સ, પેમેન્ટ લોગ્સ, રિવ્યુ મોડરેશન, રિપોર્ટ કરેલા લિસ્ટિંગ્સનું નિરાકરણ તથા Chart.js એનાલિટિક્સ અને CSV ઓર્ડર રિપોર્ટ એક્સપોર્ટનું નિરીક્ષણ કરે છે.

---

<div style="page-break-after: always;"></div>

## 2. ગૂજરાત વિદ્યાપીઠનો પરિચય

ગુજરાત વિદ્યાપીઠ એ ગુજરાત રાજ્યના અમદાવાદ શહેરમાં આવેલી એક જાણીતી શૈક્ષણિક સંસ્થા છે. તેની સ્થાપના રાષ્ટ્રપિતા મહાત્મા ગાંધીજી દ્વારા **18 ઓક્ટોબર, 1920** ના રોજ કરવામાં આવી હતી. ગુજરાત વિદ્યાપીઠની સ્થાપના પાછળનો મુખ્ય હેતુ ભારતીય સંસ્કૃતિ, રાષ્ટ્રીય શિક્ષણ, સ્વાવલંબન, નૈતિક મૂલ્યો અને દેશસેવાની ભાવનાને પ્રોત્સાહન આપવાનો હતો. તે સમયે ભારતમાં અંગ્રેજોનું શાસન હતું અને શિક્ષણ વ્યવસ્થા પર પણ અંગ્રેજી પદ્ધતિનો પ્રભાવ હતો. આવી પરિસ્થિતિમાં મહાત્મા ગાંધીજીએ ભારતીય સંસ્કૃતિ અને રાષ્ટ્રીય વિચારો પર આધારિત શિક્ષણ આપવા માટે ગુજરાત વિદ્યાપીઠની સ્થાપના કરી હતી.

ગુજરાત વિદ્યાપીઠની શરૂઆત **રાષ્ટ્રીય વિદ્યાપીઠ (Rashtriya Vidyapith)** તરીકે કરવામાં આવી હતી. તેની સ્થાપના અસહકાર આંદોલન (Non-Cooperation Movement) ના સમયગાળા દરમિયાન કરવામાં આવી હતી. મહાત્મા ગાંધીજી માનતા હતા કે શિક્ષણ માત્ર નોકરી મેળવવા માટેનું સાધન નથી, પરંતુ તે વ્યક્તિના ચારિત્ર્ય, વિચારશક્તિ, આત્મનિર્ભરતા અને સમાજ પ્રત્યેની જવાબદારી વિકસાવવાનું મહત્વપૂર્ણ માધ્યમ છે. આ વિચારધારાને ધ્યાનમાં રાખીને ગુજરાત વિદ્યાપીઠમાં શિક્ષણ સાથે સામાજિક સેવા, શ્રમ અને નૈતિક મૂલ્યોને પણ મહત્વ આપવામાં આવ્યું છે.

મહાત્મા ગાંધીજી ગુજરાત વિદ્યાપીઠના આજીવન કુલપતિ (Chancellor) રહ્યા હતા. તેમના માર્ગદર્શન હેઠળ આ સંસ્થાએ રાષ્ટ્રીય શિક્ષણ અને સમાજસેવાના ક્ષેત્રમાં મહત્વપૂર્ણ કાર્ય કર્યું હતું. ગુજરાત વિદ્યાપીઠનો મુખ્ય ઉદ્દેશ્ય એવા વિદ્યાર્થીઓ અને કાર્યકરો તૈયાર કરવાનો છે, જેઓમાં સારા ચારિત્ર્ય, જ્ઞાન, કુશળતા, સંસ્કાર અને દેશસેવાની ભાવના હોય. આ સંસ્થા વિદ્યાર્થીઓને માત્ર પુસ્તકિયું જ્ઞાન જ નહીં, પરંતુ જીવનમાં ઉપયોગી બને તેવું વ્યવહારુ અને સામાજિક જ્ઞાન પણ આપે છે.

### ગુજરાત વિદ્યાપીઠનો ઐતિહાસિક વિકાસ (Historical Development)

ગુજરાત વિદ્યાપીઠે તેની સ્થાપના પછી શિક્ષણ અને રાષ્ટ્રીય વિકાસના ક્ષેત્રમાં સતત પ્રગતિ કરી છે. શરૂઆતના સમયમાં અહીં વિવિધ ભાષાઓ, ઇતિહાસ, ગણિત, અર્થશાસ્ત્ર, તત્ત્વજ્ઞાન, સંગીત અને અન્ય વિષયોનું શિક્ષણ આપવામાં આવતું હતું. સ્વતંત્રતા આંદોલન દરમિયાન ગુજરાત વિદ્યાપીઠના વિદ્યાર્થીઓ અને શિક્ષકોએ પણ દેશની સ્વતંત્રતા માટે મહત્વપૂર્ણ યોગદાન આપ્યું હતું.

વર્ષ 1930 થી 1935 દરમિયાન સવિનય કાનૂનભંગ આંદોલન અને વર્ષ 1942 થી 1945 દરમિયાન ભારત છોડો આંદોલનના સમયગાળામાં વિદ્યાપીઠની શૈક્ષણિક પ્રવૃત્તિઓને અસર થઈ હતી. આ સમય દરમિયાન ઘણા વિદ્યાર્થીઓ અને શિક્ષકોએ સ્વતંત્રતા આંદોલનમાં ભાગ લીધો હતો. વર્ષ 1945 પછી વિદ્યાપીઠની શૈક્ષણિક પ્રવૃત્તિઓ ફરીથી શરૂ થઈ અને સંસ્થાએ શિક્ષણના વિકાસમાં આગળ વધવાનું ચાલુ રાખ્યું.

વર્ષ 1963 માં ભારત સરકાર દ્વારા **University Grants Commission (UGC) Act, 1956** ની કલમ 3 હેઠળ ગુજરાત વિદ્યાપીઠને **Deemed to be University** નો દરજ્જો આપવામાં આવ્યો હતો. ત્યારબાદ અહીં ઉચ્ચ શિક્ષણના વિવિધ અભ્યાસક્રમો શરૂ થયા અને અનુસ્નાતક તથા સંશોધન ક્ષેત્રે પણ વિકાસ થયો.

### ગુજરાત વિદ્યાપીઠના મુખ્ય ઉદ્દેશ્યો (Main Objectives)

1. **રાષ્ટ્રીય શિક્ષણનો વિકાસ:** ભારતીય સંસ્કૃતિ, પરંપરા અને રાષ્ટ્રીય મૂલ્યો પર આધારિત શિક્ષણ આપવું.
2. **ચારિત્ર્ય નિર્માણ:** વિદ્યાર્થીઓમાં સત્ય, અહિંસા, પ્રામાણિકતા, શિસ્ત અને જવાબદારી જેવા ગુણોનો વિકાસ કરવો.
3. **સ્વાવલંબન:** વિદ્યાર્થીઓને પોતાના કાર્ય જાતે કરવાની અને આત્મનિર્ભર બનવાની પ્રેરણા આપવી.
4. **સામાજિક સેવા:** વિદ્યાર્થીઓમાં સમાજ અને દેશ પ્રત્યેની સેવા તથા જવાબદારીની ભાવના વિકસાવવી.
5. **માતૃભાષાનું મહત્વ:** શિક્ષણમાં ગુજરાતી અને અન્ય ભારતીય ભાષાઓને પ્રોત્સાહન આપવું.
6. **ગ્રામ વિકાસ:** ગ્રામ્ય વિસ્તારોના વિકાસ અને લોકોના જીવનધોરણમાં સુધારો લાવવા માટે શિક્ષણ અને તાલીમ આપવી.
7. **વ્યવહારુ શિક્ષણ:** વિદ્યાર્થીઓને માત્ર થિયરી નહીં પરંતુ પ્રેક્ટિકલ જ્ઞાન અને કૌશલ્ય પણ પૂરું પાડવું.

### ગુજરાત વિદ્યાપીઠની મુખ્ય વિશેષતાઓ (Main Features)

1. **ગાંધીવાદી શિક્ષણ પદ્ધતિ:** ગુજરાત વિદ્યાપીઠમાં મહાત્મા ગાંધીજીના વિચારો અને સિદ્ધાંતો અનુસાર શિક્ષણ આપવામાં આવે છે. સત્ય, અહિંસા, સાદગી, સ્વાવલંબન અને શ્રમનું મહત્વ સમજાવવામાં આવે છે.
2. **માતૃભાષામાં શિક્ષણ:** ગુજરાતી અને અન્ય ભારતીય ભાષાઓને પ્રાધાન્ય આપવામાં આવે છે, જેથી વિદ્યાર્થીઓ પોતાની ભાષામાં સરળતાથી જ્ઞાન મેળવી શકે.
3. **સામાજિક પ્રવૃત્તિઓ:** વિદ્યાર્થીઓને સામાજિક સેવા, ગ્રામ્ય મુલાકાત, પદયાત્રા અને વિવિધ સામાજિક પ્રવૃત્તિઓમાં ભાગ લેવા પ્રોત્સાહિત કરવામાં આવે છે.
4. **વ્યવસાયલક્ષી શિક્ષણ:** વિદ્યાર્થીઓને તેમના ભવિષ્યના વ્યવસાય માટે જરૂરી જ્ઞાન, ટેકનિકલ કુશળતા અને પ્રાયોગિક તાલીમ આપવામાં આવે છે.
5. **સંશોધન અને ઉચ્ચ શિક્ષણ:** ગુજરાત વિદ્યાપીઠમાં સ્નાતક (UG), અનુસ્નાતક (PG) અને Ph.D. જેવા ઉચ્ચ શિક્ષણના અભ્યાસક્રમો ઉપલબ્ધ છે.
6. **શિસ્ત અને સંસ્કાર:** વિદ્યાર્થીઓમાં શિસ્ત, સમયનું મહત્વ, સહકાર, સાદગી અને જવાબદારી જેવા ગુણો વિકસાવવા પર ભાર મૂકવામાં આવે છે.

---

<div style="page-break-after: always;"></div>

## 3. હાલની સિસ્ટમ (Existing System)

હાલમાં મોટાભાગની કૉલેજ અને યુનિવર્સિટી કેમ્પસમાં વિદ્યાર્થીઓ વચ્ચે વપરાયેલી શૈક્ષણિક વસ્તુઓ (જૂનાં પાઠ્યપુસ્તકો, સાયન્ટિફિક કેલ્ક્યુલેટર, ડ્રોઇંગ ટૂલ્સ, લેબ કોટ, પ્રોજેક્ટ કિટ્સ, ઇલેક્ટ્રોનિક્સ વગેરે) ની લે-વેચ માટે **કોઈ સમર્પિત ડિજિટલ પ્લેટફોર્મ ઉપલબ્ધ નથી**. આ તમામ કાર્ય મુખ્યત્વે **મેન્યુઅલ (Manual)** અને અસંગઠિત પદ્ધતિથી ચાલે છે:

1. **મૌખિક સંપર્ક અને વ્યક્તિગત પૂછપરછ (Word-of-Mouth):**
   જ્યારે કોઈ સિનિયર વિદ્યાર્થી સેમેસ્ટર પૂર્ણ થયા બાદ પુસ્તકો કે સાધનો વેચવા માંગે છે, ત્યારે તે મિત્રો, રૂમમેટ્સ કે હોસ્ટેલના પરિચિતોને મૌખિક રીતે જણાવે છે. જુનિયર વિદ્યાર્થીઓએ રૂબરૂ જઈને પૂછપરછ કરવી પડે છે.
2. **બિનસત્તાવાર WhatsApp ગ્રુપ્સ અને નોટિસ બોર્ડ:**
   ઘણા વિદ્યાર્થીઓ કૉલેજના અનૌપચારિક WhatsApp ગ્રુપ્સ કે હોસ્ટેલ નોટિસ બોર્ડ પર હાથથી લખેલી ચિઠ્ઠી કે ટેક્સ્ટ મેસેજ મૂકે છે. રોજના સેંકડો અન્ય મેસેજ આવવાથી વેચાણની પોસ્ટ થોડા કલાકોમાં દબાઈ જાય છે.
3. **વસ્તુની વિગતો અને ફોટાની અલગ-અલગ આપ-લે:**
   રસ ધરાવતા દરેક વિદ્યાર્થીને વેચનારે વારંવાર ફોન કે મેસેજ દ્વારા ફોટા, કિંમત અને સ્થિતિ મોકલવી પડે છે. વસ્તુ વેચાઈ ગયા પછી પણ જૂની પોસ્ટના કારણે ફોન આવતા રહે છે.
4. **મેન્યુઅલ ભાવતાલ અને મુલાકાત:**
   ખરીદદાર અને વેચનાર ફોન કે મેસેજથી ભાવ નક્કી કરે છે અને કેમ્પસમાં ગમે તે જગ્યાએ મળવાનું ગોઠવે છે.
5. **રોકડ વ્યવહાર અને રેકોર્ડનો અભાવ:**
   વસ્તુનું હેન્ડઓવર અને ચુકવણી રોકડ (Cash) કે વ્યક્તિગત UPI થી કોઈ સત્તાવાર ઓર્ડર નંબર, ડિજિટલ રસીદ કે એડમિન ઓડિટ વગર થાય છે.

### 3.1 સિસ્ટમ ફ્લો ચાર્ટ (Existing System Flowchart)

```mermaid
flowchart TD
    Start(["Start: Manual Campus Buy / Sell Process"]) --> Role{"Student Role?"}

    Role -->|"Seller (Senior Student)"| S1["Write product info manually or tell friends"]
    S1 --> S2["Post on Notice Board or WhatsApp Group"]
    S2 --> S3["Wait for random phone calls or messages"]
    S3 --> S4{"Interested Buyer Found?"}
    S4 -->|"No (Post buried / unnoticed)"| S5["Item remains unused / unsold in hostel"]
    S5 --> EndNode(["End"])
    S4 -->|"Yes"| S6["Manually share photos and price to each caller"]
    S6 --> S7["Negotiate price manually via call or chat"]

    Role -->|"Buyer (Junior Student)"| B1["Ask seniors manually or scroll old chat groups"]
    B1 --> B2{"Required Item Found?"}
    B2 -->|"No"| B3["Forced to buy expensive new item from market"]
    B3 --> EndNode
    B2 -->|"Yes"| B4["Contact seller personally via phone or WhatsApp"]
    B4 --> B5["Request item condition, photos and price manually"]
    B5 --> S7

    S7 --> M1{"Price & Random Meetup Agreed?"}
    M1 -->|"No"| S3
    M1 -->|"Yes"| M2["Meet at unverified campus spot"]
    M2 --> M3["Check item physically & pay Cash manually"]
    M3 --> M4["No Digital Receipt, No Order History, No Review, No Admin Record"]
    M4 --> EndNode
```

---

<div style="page-break-after: always;"></div>

## 4. હાલની સિસ્ટમની સમસ્યા (Problems in Existing System)

1. **કેન્દ્રિય પ્લેટફોર્મ અને સર્ચ સુવિધાનો અભાવ:**
   તમામ માહિતી અલગ-અલગ WhatsApp ગ્રુપ્સ અને નોટિસ બોર્ડમાં વિખરાયેલી હોવાથી વિદ્યાર્થીઓ કેટેગરી, કિંમત કે સ્થિતિ મુજબ વસ્તુ સર્ચ કે ફિલ્ટર કરી શકતા નથી.
2. **ઓળખની ચકાસણી અને વિશ્વસનીયતાનો અભાવ:**
   કૉલેજ Email OTP જેવી કોઈ પ્રમાણિત ચકાસણી ન હોવાથી અનધિકૃત વ્યક્તિઓ કે સ્પામ પોસ્ટ આવવાની શક્યતા રહે છે.
3. **સમય અને મહેનતનો વધુ વ્યય:**
   વેચનારે દરેક ખરીદદારને અલગથી ફોટા અને વિગતો મોકલવી પડે છે. વસ્તુ વેચાઈ ગયા પછી પણ સ્ટેટસ અપડેટ ન થતાં ફોન-મેસેજ ચાલુ રહે છે.
4. **વ્યવહારનો કોઈ રેકોર્ડ કે ડિજિટલ રસીદ નહીં:**
   રોકડ વ્યવહારમાં કોઈ Order ID, Transaction ID કે પ્રિન્ટેબલ રસીદ મળતી નથી; વિવાદ થાય ત્યારે કોઈ પુરાવો રહેતો નથી.
5. **નિર્ધારિત અને સુરક્ષિત મીટઅપ સ્થળોનો અભાવ:**
   કૉલેજ દ્વારા માન્ય સુરક્ષિત મીટઅપ પોઇન્ટ્સ ન હોવાથી અસંગઠિત સ્થળોએ મળવું પડે છે.
6. **રિવ્યુ અને મોડરેશનનો અભાવ:**
   વેચનાર કે વસ્તુ અંગે Verified Buyer Reviews જોવા મળતા નથી અને શંકાસ્પદ લિસ્ટિંગ સામે રિપોર્ટ કરવાની કોઈ પદ્ધતિ નથી.
7. **શૈક્ષણિક સંસાધનોનો બગાડ અને આર્થિક બોજ:**
   યોગ્ય ખરીદદાર ન મળવાથી ઉપયોગી પુસ્તકો અને સાધનો વણવપરાયેલાં પડી રહે છે, જ્યારે જુનિયર વિદ્યાર્થીઓએ મોંઘા ભાવે નવી વસ્તુ ખરીદવી પડે છે.

---

<div style="page-break-after: always;"></div>

## 5. નવી સિસ્ટમની જરૂરિયાત (Need for New System)

હાલની મેન્યુઅલ સિસ્ટમની તમામ મર્યાદાઓને દૂર કરવા માટે એક આધુનિક, સુરક્ષિત અને સ્વયંસંચાલિત ઓનલાઈન કેમ્પસ માર્કેટપ્લેસ (**CollegeMarket**) ની જરૂરિયાત છે:

- **24×7 કેન્દ્રિય ડિજિટલ પ્લેટફોર્મ:**
  વિદ્યાર્થીઓ ગમે ત્યારે મોબાઇલ કે લેપટોપથી કેમ્પસમાં ઉપલબ્ધ તમામ વસ્તુઓ એક જ જગ્યાએ જોઈ શકે અને પોતાની વસ્તુ લિસ્ટ કરી શકે.
- **પ્રમાણિત વિદ્યાર્થી સમુદાય (Email OTP Verification):**
  6-અંકના ક્રિપ્ટોગ્રાફિક Email OTP દ્વારા ચકાસણી થતી હોવાથી માત્ર અધિકૃત વિદ્યાર્થીઓ જ પ્લેટફોર્મમાં જોડાઈ શકે.
- **ઝડપી સર્ચ, ફિલ્ટરિંગ અને ઓટોમેટિક સ્ટેટસ અપડેટ:**
  કેટેગરી, કીવર્ડ, કિંમતની રેન્જ, સ્થિતિ (`New`, `Like New`, `Good`, `Fair`) અને સેલર પ્રકાર (`Official` vs `Student`) મુજબ ઝડપી સર્ચ મળે અને ખરીદી થતાં જ પ્રોડક્ટ આપમેળે `available` માંથી `sold` થાય.
- **સંકલિત કાર્ટ, સુરક્ષિત ચેકઆઉટ અને પ્રિન્ટેબલ રસીદ:**
  એકથી વધુ વસ્તુઓ કાર્ટમાં ઉમેરી, માન્ય કેમ્પસ મીટઅપ પોઇન્ટ પસંદ કરીને Simulated Demo Payment (`UPI`, `Card`, `Net Banking`, `Wallet`) દ્વારા ઓર્ડર કન્ફર્મ કરી A4 Printable Receipt મેળવી શકાય.
- **બિલ્ટ-ઇન લાઈવ ચેટ અને વેરિફાઈડ રિવ્યુ:**
  પર્સનલ નંબર શેર કર્યા વગર પ્લેટફોર્મની અંદર જ Product-Context Direct Chat થઈ શકે અને વાસ્તવિક ખરીદદારો રેટિંગ/રિવ્યુ આપી શકે.
- **એડમિન મોડરેશન, CMS અને એનાલિટિક્સ:**
  રિપોર્ટ કરેલા લિસ્ટિંગ્સ પર કાર્યવાહી, કેમ્પસ બેનર્સ/ઓફર્સ/જાહેરાતોનું સંચાલન, Chart.js ગ્રાફ્સ અને CSV ઓર્ડર રિપોર્ટ એક્સપોર્ટ મળી રહે.

---

<div style="page-break-after: always;"></div>

## 6. સૂચિત સિસ્ટમ – Proposed System

### 6.1 ઉદ્દેશ્યો (Objectives)

1. **Aurora Flow Design System** (Bootstrap 5 + Poppins + Glassmorphism) સાથે વિદ્યાર્થીઓ અને એડમિન માટે આકર્ષક, રિસ્પોન્સિવ કેમ્પસ માર્કેટપ્લેસ પ્લેટફોર્મ પૂરું પાડવું.
2. 6-અંકના Email OTP વેરિફિકેશન (5-મિનિટ એક્સપાયરી, 30-સેકન્ડ રિસેન્ડ કૂલડાઉન, 5-પ્રયાસ બ્રુટ-ફોર્સ રક્ષણ), Werkzeug Password Hashing અને Flask-WTF CSRF Protection દ્વારા ઉચ્ચ સુરક્ષા આપવી.
3. વિદ્યાર્થીઓને **Buy Branch** (Search, Filter, Wishlist, Cart, Checkout) અને **Sell Branch** (Multi-image Listing up to 5 photos, Seller Order Management) બંનેની સરળ સુવિધા એક જ એકાઉન્ટમાં આપવી.
4. SQLite `BEGIN IMMEDIATE` એટોમિક ટ્રાન્ઝેક્શન અને `checkout_nonce` દ્વારા ડુપ્લીકેટ સબમિશન તથા રેસ-કન્ડિશન અટકાવવી.
5. નિર્ધારિત **Approved Campus Meetup Points** પર સુરક્ષિત હેન્ડઓવર, A4 પ્રિન્ટેબલ ડિજિટલ રસીદ, Chart.js એનાલિટિક્સ અને CSV રિપોર્ટ એક્સપોર્ટ પૂરા પાડવા.

### 6.2 પ્રોજેક્ટનો અવકાશ (Scope of the Project)

**સિસ્ટમ શું કરશે (In-Scope):**
- **Role-Based Access Control (RBAC):** `Student` (Buyer & Seller) અને `Admin` માટે અલગ ડેશબોર્ડ અને સુરક્ષિત રૂટ નિયંત્રણ.
- **Authentication & Security:** Email OTP Registration, Login (Email અથવા Phone દ્વારા), Anti-Enumeration Forgot/Reset Password OTP, Account Deactivation પર તાત્કાલિક લોગઆઉટ.
- **Product & Inventory Management:** વધુમાં વધુ 5 Pillow-Verified ઇમેજ અપલોડ, કેટેગરી/સ્થિતિ/કિંમત ફિલ્ટર, 9-item પેજિનેશન, વિશલિસ્ટ, અને કાર્ટ.
- **Checkout, Payments & Orders:** માન્ય મીટઅપ પોઇન્ટ પસંદગી, Simulated Demo Payment (Success અને Failure બંને ફ્લો), ઓર્ડર કેન્સલેશન (ઓટોમેટિક પ્રોડક્ટ રીસ્ટોર અને રિફંડ માર્ક), અને સેલર ઓર્ડર ટ્રેકિંગ.
- **Communication, Reviews & Admin CMS:** લાઈવ પોલિંગ ચેટ (`/messages/poll`), વેરિફાઈડ બાયર રિવ્યુ, પ્રોડક્ટ રિપોર્ટિંગ, હોમપેજ બેનર્સ, ઓફર્સ, જાહેરાતો, મીટઅપ લોકેશન્સ, Chart.js ડેશબોર્ડ અને CSV એક્સપોર્ટ.

**સિસ્ટમ શું નહીં કરે (Out-of-Scope):**
- હાલના વર્ઝનમાં પેમેન્ટ **Simulated Demo Payment** મોડ પર કાર્ય કરે છે; લાઈવ બેંકિંગ/Razorpay ગેટવે દ્વારા વાસ્તવિક નાણાકીય કપાત થતી નથી.
- બહારના કૂરિયર કે હોમ-ડિલિવરી લોજિસ્ટિક્સ સામેલ નથી; હેન્ડઓવર માત્ર માન્ય કેમ્પસ મીટઅપ પોઇન્ટ્સ પર થાય છે.
- હાલમાં ફક્ત એક જ કૉલેજ કેમ્પસ પૂરતું કાર્યક્ષેત્ર છે (Multi-College Federation હાલમાં સામેલ નથી).

### 6.3 System Features & New System Modules

“Divide and Conquer” સિદ્ધાંત મુજબ **CollegeMarket** સિસ્ટમને નીચેના **9 મુખ્ય મોડ્યુલ્સ** માં વિભાજિત કરવામાં આવી છે:

1. **Authentication, Email OTP & Password Reset Module** (`/register`, `/verify-otp`, `/resend-otp`, `/login`, `/logout`, `/forgot-password`, `/reset-password`):
   - `secrets.SystemRandom()` વડે 6-અંકનો ક્રિપ્ટોગ્રાફિક OTP (5 મિનિટ એક્સપાયરી, 30 સેકન્ડ કૂલડાઉન, મહત્તમ 5 ખોટા પ્રયાસો).
   - SMTP નિષ્ફળ જાય તો પેન્ડિંગ OTP રેકોર્ડ આપમેળે રોલબેક થાય છે. જાહેર રજીસ્ટ્રેશન હંમેશા `'Student'` રોલથી જ થાય છે.
2. **Storefront & Product Discovery (Buy Branch) Module** (`/`, `/products`, `/product/<pid>`):
   - ડાયનેમિક બેનર્સ, કેમ્પસ જાહેરાતો, ઓફર્સ, Official & Featured પ્રોડક્ટ્સ, મલ્ટિ-ક્રાઇટેરિયા પેરામીટરાઇઝ્ડ SQL સર્ચ/ફિલ્ટર અને 9-પ્રોડક્ટ પેજિનેશન.
3. **Seller Listing & Inventory Management (Sell Branch) Module** (`/add_product`, `/product/edit/<pid>`, `/product/toggle_status/<pid>`, `/product/delete/<pid>`):
   - વધુમાં વધુ 5 ફોટા (5 MB max, Pillow verification), સુરક્ષિત Relist કન્ફર્મેશન ગાર્ડ અને ડિલીટ વખતે અનાવશ્યક ફાઈલોની સફાઈ.
4. **Shopping Cart & Wishlist Module** (`/cart`, `/cart/add/<pid>`, `/cart/update/<item_id>`, `/cart/remove/<item_id>`, `/wishlist`, `/wishlist/move_to_cart/<wid>`):
   - અલગ `cart` અને `cart_items` ટેબલ્સ; પોતાની અથવા `sold` વસ્તુ કાર્ટમાં ઉમેરવા સામે બિઝનેસ ગાર્ડ્સ.
5. **Checkout, Simulated Demo Payment & Order Management Module** (`/checkout`, `/payment/success/<tx_id>`, `/payment/failed/<tx_id>`, `/orders`, `/order/<order_id>`, `/order/<order_id>/cancel`, `/seller/orders`):
   - `checkout_nonce` વડે રિપ્લે પ્રોટેક્શન, `BEGIN IMMEDIATE` એટોમિક ચેકઆઉટ, `TXN-CM-...` ટ્રાન્ઝેક્શન ID, A4 પ્રિન્ટેબલ રસીદ અને ઓર્ડર કેન્સલેશન પર પ્રોડક્ટ પુનઃઉપલબ્ધ (`available`).
6. **Live Direct Messaging (Chat) Module** (`/messages`, `/messages/poll`):
   - પ્રોડક્ટ સંદર્ભ સાથે બાયર-સેલર ચેટ અને `/messages/poll` દ્વારા રીઅલ-ટાઇમ મેસેજ તથા અનરીડ કાઉન્ટ અપડેટ.
7. **Verified Buyer Reviews & Product Reporting Module** (`/product/<pid>/review`, `/product/<pid>/report`):
   - ફક્ત વાસ્તવિક ખરીદદાર જ 1–5 સ્ટાર રિવ્યુ આપી શકે છે; શંકાસ્પદ લિસ્ટિંગ સામે રિપોર્ટ નોંધાવી શકાય છે.
8. **Student Dashboard & Academic Profile Module** (`/dashboard`, `/profile`, `/profile/change-password/send-otp`):
   - Buy/Sell આંકડા, Department/Semester/Academic Year/Hostel અપડેટ, પ્રોફાઇલ ફોટો અપલોડ અને OTP-આધારિત પાસવર્ડ ચેન્જ.
9. **Campus Admin Control Center & CMS Module** (`/admin`, `/admin/users`, `/admin/products`, `/admin/categories`, `/admin/orders`, `/admin/payments`, `/admin/reviews`, `/admin/reports`, `/admin/offers-announcements`, `/admin/banners`, `/admin/meetup-locations`, `/admin/export/orders-csv`):
   - 6 KPI કાર્ડ્સ, 3 Chart.js ગ્રાફ્સ, યુઝર/પ્રોડક્ટ/કેટેગરી/CMS CRUD, રિપોર્ટ મોડરેશન અને `_csv_safe()` ફોર્મ્યુલા-ઇન્જેક્શન સુરક્ષિત CSV એક્સપોર્ટ.

### 6.4 Development Environment: Hardware & Software

| Category | Specification / Technology Used |
|---|---|
| **Processor & RAM** | Dual-Core / Intel Core i5 or Ryzen 5, 4 GB Min (8 GB Recommended), 10 GB SSD |
| **Operating System** | Microsoft Windows 10 / Windows 11 (Cross-platform compatible) |
| **Backend Language & Framework** | Python 3.12 (`3.12.10`), Flask (`>=2.3.0`, tested `3.0.0`), Jinja2 (`3.1.6`) |
| **Security Libraries** | Flask-WTF (`>=1.2.0`, `1.3.0` CSRFProtect), Werkzeug (`>=2.3.0`, `3.0.1` Password Hashing), `python-dotenv` (`>=1.0.0`, `1.2.4`) |
| **Image Processing** | Pillow / PIL (`>=10.0.0`, `13.0.0`) |
| **Database** | SQLite 3 (`marketplace.db`, `schema.sql`, `PRAGMA foreign_keys = ON`) |
| **Frontend & Visualization** | HTML5, CSS3 (`Aurora Flow`), JavaScript (ES6), Bootstrap `v5.3.0`, FontAwesome 6, Poppins Font, Chart.js `v4.4.3` |
| **Email & Testing** | Python `smtplib` (Gmail SMTP TLS / Mock OTP Test Mode), Python `unittest` (59 Automated Tests) |

### 6.5 DFD (DATA FLOW DIAGRAM) & UML Diagrams

#### DFD – Level 0 (Context Diagram)

```mermaid
flowchart LR
    Guest["Guest Visitor"] -->|"Browse Storefront / Register Data"| System(("0.0 CollegeMarket System"))
    System -->|"Product Catalog / OTP Email / Banners"| Guest

    Student["Student (Buyer & Seller)"] -->|"OTP / Login / Listing / Cart / Checkout / Chat / Review / Report"| System
    System -->|"Search Results / Digital Receipt / Order Status / Live Chat"| Student

    Admin["Campus Administrator"] -->|"User Control / CMS / Categories / Moderation / Meetup Points"| System
    System -->|"Analytics Charts / Audit Logs / Orders CSV Report"| Admin

    SMTP["SMTP Email Server"] <-->|"Dispatch 6-Digit OTP Emails"| System
```

#### DFD – Level 1 (Detailed Processes & Data Stores)

```mermaid
flowchart TD
    Student["Student (Buyer / Seller)"]
    Admin["Campus Admin"]
    SMTP["SMTP Mail Service"]

    P1(("1.0 Auth & OTP Verification"))
    P2(("2.0 Product Catalog & Sell Listing"))
    P3(("3.0 Cart, Wishlist & Checkout"))
    P4(("4.0 Order & Demo Payment"))
    P5(("5.0 Messaging, Reviews & Reports"))
    P6(("6.0 Admin CMS & Analytics"))

    D1[("D1: users & email_otp")]
    D2[("D2: products, product_images & categories")]
    D3[("D3: cart, cart_items & wishlist")]
    D4[("D4: orders, order_items & payments")]
    D5[("D5: messages, reviews & product_reports")]
    D6[("D6: banners, offers, announcements, meetup_locations")]

    Student -->|"Register / Login / Reset Info"| P1
    P1 <-->|"Verify OTP & Credentials"| D1
    P1 -->|"Send OTP"| SMTP

    Student -->|"Add/Edit/Search Products"| P2
    P2 <-->|"Read/Write Listings"| D2
    P2 -->|"Active CMS & Categories"| D6

    Student -->|"Add to Cart / Wishlist"| P3
    P3 <-->|"Update Cart/Wishlist"| D3
    P3 -->|"Check Availability"| D2

    P3 -->|"Submit Order & Payment Mode"| P4
    P4 <-->|"Create Order, Mark Sold, Log Tx"| D4
    P4 -->|"Update Status to sold"| D2
    P4 -->|"Printable Receipt / Tx Result"| Student

    Student -->|"Send Chat / Review / Report"| P5
    P5 <-->|"Store Messages/Reviews/Reports"| D5
    P5 -->|"Verify Order Eligibility"| D4

    Admin -->|"Manage Users, CMS, Moderation, Export"| P6
    P6 <--> D1
    P6 <--> D2
    P6 <--> D4
    P6 <--> D5
    P6 <--> D6
    P6 -->|"Charts & CSV Report"| Admin
```

### 6.6 Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    USERS ||--o{ PRODUCTS : "sells (seller_id)"
    CATEGORIES ||--o{ PRODUCTS : "categorizes (category_id)"
    PRODUCTS ||--o{ PRODUCT_IMAGES : "has (product_id)"
    USERS ||--|| CART : "owns (user_id)"
    CART ||--o{ CART_ITEMS : "contains (cart_id)"
    PRODUCTS ||--o{ CART_ITEMS : "added_to (product_id)"
    USERS ||--o{ ORDERS : "places (buyer_id)"
    ORDERS ||--o{ ORDER_ITEMS : "includes (order_id)"
    PRODUCTS ||--o{ ORDER_ITEMS : "purchased_in (product_id)"
    ORDERS ||--o| PAYMENTS : "settled_by (order_id)"
    USERS ||--o{ PAYMENTS : "initiates (user_id)"
    USERS ||--o{ WISHLIST : "saves (user_id)"
    PRODUCTS ||--o{ WISHLIST : "saved_in (product_id)"
    USERS ||--o{ REVIEWS : "writes (user_id)"
    PRODUCTS ||--o{ REVIEWS : "reviewed_in (product_id)"
    USERS ||--o{ MESSAGES : "sends (sender_id)"
    USERS ||--o{ MESSAGES : "receives (receiver_id)"
    PRODUCTS ||--o{ MESSAGES : "context_for (product_id)"
    PRODUCTS ||--o{ PRODUCT_REPORTS : "reported_in (product_id)"
    USERS ||--o{ PRODUCT_REPORTS : "reports (reporter_id)"
    USERS ||--o{ PRODUCT_REPORTS : "reviews_report (reviewed_by)"
    USERS ||--o{ ANNOUNCEMENTS : "creates (created_by)"
    USERS ||--o{ OFFERS : "creates (created_by)"
    USERS ||--o{ HOMEPAGE_BANNERS : "creates (created_by)"
```

### 6.7 Data Dictionary / Data Design (`marketplace.db`)

**CollegeMarket** ડેટાબેઝ (`schema.sql`) ના કુલ **18 SQLite ટેબલ્સ** ની રચના નીચે મુજબ છે (`PRAGMA foreign_keys = ON`):

#### 1. `users`
| Field | Data Type / Constraints | Description |
|---|---|---|
| `user_id` | `INTEGER (PK AUTOINCREMENT)` | દરેક Student અથવા Admin માટે Unique ID. |
| `name` | `VARCHAR(100) NOT NULL` | યુઝરનું પૂરું નામ. |
| `email` | `VARCHAR(120) UNIQUE NOT NULL` | લોગિન અને OTP માટે કૉલેજ ઈમેલ એડ્રેસ. |
| `password` | `VARCHAR(255) NOT NULL` | Werkzeug વડે હેશ કરેલ સુરક્ષિત પાસવર્ડ. |
| `phone` | `VARCHAR(20)` | મોબાઇલ / WhatsApp નંબર. |
| `profile` | `VARCHAR(255) DEFAULT 'default_avatar.png'` | પ્રોફાઇલ ફોટો ફાઇલનું નામ. |
| `role` | `VARCHAR(20) DEFAULT 'Student'` | યુઝર `Student` છે કે `Admin` તે દર્શાવે છે. |
| `is_active` | `INTEGER DEFAULT 1` | એકાઉન્ટ Active (`1`) છે કે Deactivated (`0`). |
| `is_verified` | `INTEGER DEFAULT 1` | Email OTP વેરિફિકેશન સ્થિતિ. |
| `department` | `VARCHAR(100)` | વિદ્યાર્થીનો વિભાગ (દા.ત., BCA, CSE). |
| `semester` | `VARCHAR(30)` | વિદ્યાર્થીનું વર્તમાન સેમેસ્ટર. |
| `academic_year` | `VARCHAR(30)` | શૈક્ષણિક વર્ષ. |
| `hostel_block` | `VARCHAR(100)` | હોસ્ટેલ અથવા કેમ્પસ બ્લોક. |
| `created_at` | `DATETIME DEFAULT CURRENT_TIMESTAMP` | એકાઉન્ટ બનાવ્યાની તારીખ અને સમય. |

#### 2. `categories`
| Field | Data Type / Constraints | Description |
|---|---|---|
| `category_id` | `INTEGER (PK AUTOINCREMENT)` | દરેક Category નો Unique ID. |
| `category_name` | `VARCHAR(100) UNIQUE NOT NULL` | Category નું નામ (દા.ત., Books, Electronics). |
| `description` | `TEXT` | Category વિશેની વિગત. |
| `icon` | `VARCHAR(80) DEFAULT 'fas fa-tag'` | FontAwesome આઇકોન ક્લાસ. |
| `image` | `VARCHAR(255)` | વૈકલ્પિક Category ઇમેજ. |
| `is_active` | `INTEGER DEFAULT 1` | Category સ્ટોરફ્રન્ટમાં સક્રિય છે કે નહીં. |

#### 3. `products`
| Field | Data Type / Constraints | Description |
|---|---|---|
| `product_id` | `INTEGER (PK AUTOINCREMENT)` | દરેક Product નો Unique ID. |
| `product_name` | `VARCHAR(150) NOT NULL` | વસ્તુનું શીર્ષક. |
| `description` | `TEXT` | વસ્તુની વિગતવાર માહિતી. |
| `price` | `DECIMAL(10, 2) CHECK (price >= 0)` | વેચાણ કિંમત (INR ₹). |
| `condition` | `VARCHAR(50) DEFAULT 'Good'` | વસ્તુની સ્થિતિ (`New`, `Like New`, `Good`, `Fair`). |
| `image` | `VARCHAR(255) DEFAULT 'default_product.png'` | મુખ્ય પ્રોડક્ટ ફોટો. |
| `seller_id` | `INTEGER (FK -> users.user_id)` | વસ્તુ વેચનાર યુઝરનો ID. |
| `category_id` | `INTEGER (FK -> categories.category_id)` | પ્રોડક્ટની કેટેગરી ID. |
| `status` | `VARCHAR(20) DEFAULT 'available'` | પ્રોડક્ટ સ્થિતિ (`available` અથવા `sold`). |
| `is_official` | `INTEGER DEFAULT 0` | કૉલેજ ઓફિશિયલ સ્ટોરની વસ્તુ છે કે નહીં. |
| `is_featured` | `INTEGER DEFAULT 0` | હોમપેજ પર Featured દર્શાવવી કે નહીં. |
| `stock_quantity` | `INTEGER DEFAULT 1` | ઉપલબ્ધ જથ્થો. |
| `created_at` | `DATETIME DEFAULT CURRENT_TIMESTAMP` | લિસ્ટિંગ બનાવ્યાની તારીખ અને સમય. |

#### 4. `product_images`
| Field | Data Type / Constraints | Description |
|---|---|---|
| `image_id` | `INTEGER (PK AUTOINCREMENT)` | દરેક ઇમેજનો Unique ID. |
| `product_id` | `INTEGER (FK -> products.product_id)` | સંબંધિત પ્રોડક્ટ ID. |
| `filename` | `VARCHAR(255) NOT NULL` | અપલોડ કરેલી ફાઇલનું નામ. |
| `is_primary` | `INTEGER DEFAULT 0` | પ્રાઇમરી ફોટો (`1`) છે કે ગેલેરી ફોટો (`0`). |
| `created_at` | `DATETIME DEFAULT CURRENT_TIMESTAMP` | અપલોડ તારીખ-સમય. |

#### 5. `cart`
| Field | Data Type / Constraints | Description |
|---|---|---|
| `cart_id` | `INTEGER (PK AUTOINCREMENT)` | દરેક યુઝર કાર્ટનો Unique ID. |
| `user_id` | `INTEGER UNIQUE (FK -> users.user_id)` | કાર્ટ ધરાવનાર યુઝરનો ID. |
| `created_at` | `DATETIME DEFAULT CURRENT_TIMESTAMP` | કાર્ટ બનાવ્યાનો સમય. |

#### 6. `cart_items`
| Field | Data Type / Constraints | Description |
|---|---|---|
| `cart_item_id` | `INTEGER (PK AUTOINCREMENT)` | કાર્ટ આઇટમનો Unique ID. |
| `cart_id` | `INTEGER (FK -> cart.cart_id)` | સંબંધિત કાર્ટ ID. |
| `product_id` | `INTEGER (FK -> products.product_id)` | કાર્ટમાં ઉમેરેલ પ્રોડક્ટ ID (`UNIQUE(cart_id, product_id)`). |
| `quantity` | `INTEGER DEFAULT 1` | ખરીદવાનો જથ્થો. |
| `added_at` | `DATETIME DEFAULT CURRENT_TIMESTAMP` | કાર્ટમાં ઉમેર્યાનો સમય. |

#### 7. `orders`
| Field | Data Type / Constraints | Description |
|---|---|---|
| `order_id` | `INTEGER (PK AUTOINCREMENT)` | દરેક ઓર્ડરનો Unique ID. |
| `buyer_id` | `INTEGER (FK -> users.user_id)` | ખરીદનાર વિદ્યાર્થીનો ID. |
| `total_amount` | `DECIMAL(10, 2)` | ઓર્ડરની કુલ રકમ. |
| `meetup_point` | `VARCHAR(150) DEFAULT 'Central Library Lawn'` | પસંદ કરેલ કેમ્પસ મીટઅપ સ્થળ. |
| `delivery_note` | `TEXT` | ખરીદદારની ખાસ સૂચના. |
| `order_date` | `DATETIME DEFAULT CURRENT_TIMESTAMP` | ઓર્ડર કર્યાની તારીખ-સમય. |
| `status` | `VARCHAR(30) DEFAULT 'Confirmed'` | `Confirmed`, `In Progress`, `Delivered`, `Cancelled`. |

#### 8. `order_items`
| Field | Data Type / Constraints | Description |
|---|---|---|
| `order_item_id` | `INTEGER (PK AUTOINCREMENT)` | ઓર્ડર આઇટમનો Unique ID. |
| `order_id` | `INTEGER (FK -> orders.order_id)` | સંબંધિત ઓર્ડર ID. |
| `product_id` | `INTEGER (FK -> products.product_id)` | ખરીદેલ પ્રોડક્ટ ID. |
| `quantity` | `INTEGER DEFAULT 1` | ખરીદેલ જથ્થો. |
| `price_at_purchase` | `DECIMAL(10, 2)` | ખરીદી સમયની પ્રોડક્ટ કિંમત. |

#### 9. `wishlist`
| Field | Data Type / Constraints | Description |
|---|---|---|
| `wishlist_id` | `INTEGER (PK AUTOINCREMENT)` | વિશલિસ્ટ રેકોર્ડનો Unique ID. |
| `user_id` | `INTEGER (FK -> users.user_id)` | યુઝર ID. |
| `product_id` | `INTEGER (FK -> products.product_id)` | સેવ કરેલ પ્રોડક્ટ ID (`UNIQUE(user_id, product_id)`). |
| `added_date` | `DATETIME DEFAULT CURRENT_TIMESTAMP` | ઉમેર્યાની તારીખ. |

#### 10. `reviews`
| Field | Data Type / Constraints | Description |
|---|---|---|
| `review_id` | `INTEGER (PK AUTOINCREMENT)` | રિવ્યુનો Unique ID. |
| `user_id` | `INTEGER (FK -> users.user_id)` | રિવ્યુ આપનાર ખરીદદાર ID. |
| `product_id` | `INTEGER (FK -> products.product_id)` | પ્રોડક્ટ ID. |
| `rating` | `INTEGER CHECK (rating BETWEEN 1 AND 5)` | 1 થી 5 સ્ટાર રેટિંગ. |
| `comment` | `TEXT` | રિવ્યુની ટિપ્પણી. |
| `review_date` | `DATETIME DEFAULT CURRENT_TIMESTAMP` | રિવ્યુ તારીખ-સમય. |

#### 11. `messages`
| Field | Data Type / Constraints | Description |
|---|---|---|
| `message_id` | `INTEGER (PK AUTOINCREMENT)` | મેસેજનો Unique ID. |
| `sender_id` | `INTEGER (FK -> users.user_id)` | મોકલનાર યુઝર ID. |
| `receiver_id` | `INTEGER (FK -> users.user_id)` | મેળવનાર યુઝર ID. |
| `product_id` | `INTEGER (FK -> products.product_id)` | વૈકલ્પિક પ્રોડક્ટ સંદર્ભ. |
| `message` | `TEXT NOT NULL` | ચેટ મેસેજનું લખાણ. |
| `sent_date` | `DATETIME DEFAULT CURRENT_TIMESTAMP` | મોકલ્યાનો સમય. |
| `status` | `VARCHAR(20) DEFAULT 'unread'` | `unread` અથવા `read`. |

#### 12. `payments`
| Field | Data Type / Constraints | Description |
|---|---|---|
| `payment_id` | `INTEGER (PK AUTOINCREMENT)` | પેમેન્ટનો Unique ID. |
| `order_id` | `INTEGER (FK -> orders.order_id)` | ઓર્ડર ID (નિષ્ફળ પેમેન્ટ માટે `NULL`). |
| `user_id` | `INTEGER (FK -> users.user_id)` | ચુકવણી કરનાર યુઝર ID. |
| `transaction_id` | `VARCHAR(64) UNIQUE NOT NULL` | યુનિક ટ્રાન્ઝેક્શન ID (`TXN-CM-...`). |
| `amount` | `DECIMAL(10, 2)` | ચુકવણીની રકમ (INR ₹). |
| `payment_method` | `VARCHAR(80) NOT NULL` | UPI, Card, Net Banking, Wallet. |
| `payment_mode` | `VARCHAR(30) DEFAULT 'Simulated Demo'` | પેમેન્ટ મોડ. |
| `failure_reason` | `VARCHAR(255)` | નિષ્ફળ પેમેન્ટનું કારણ. |
| `payment_date` | `DATETIME DEFAULT CURRENT_TIMESTAMP` | ટ્રાન્ઝેક્શન તારીખ-સમય. |
| `status` | `VARCHAR(30) DEFAULT 'Completed'` | `Completed`, `Failed`, `Refunded`. |

#### 13. `email_otp`
| Field | Data Type / Constraints | Description |
|---|---|---|
| `otp_id` | `INTEGER (PK AUTOINCREMENT)` | OTP રેકોર્ડ ID. |
| `email` | `VARCHAR(120) UNIQUE NOT NULL` | વેરિફિકેશન ઈમેલ. |
| `otp_hash` | `VARCHAR(255) NOT NULL` | હેશ કરેલ 6-અંકનો OTP. |
| `name` | `VARCHAR(100) NOT NULL` | પેન્ડિંગ યુઝરનું નામ. |
| `password_hash` | `VARCHAR(255) NOT NULL` | હેશ કરેલ પાસવર્ડ. |
| `phone` | `VARCHAR(20)` | ફોન નંબર. |
| `role` | `VARCHAR(20) DEFAULT 'Student'` | રોલ. |
| `purpose` | `VARCHAR(20) DEFAULT 'signup'` | `signup`, `reset`, `change_pwd`. |
| `attempts` | `INTEGER DEFAULT 0` | ખોટા OTP પ્રયાસોની ગણતરી (Max 5). |
| `created_at` | `DATETIME DEFAULT CURRENT_TIMESTAMP` | OTP જનરેટ સમય. |
| `expires_at` | `DATETIME NOT NULL` | એક્સપાયરી સમય (+5 મિનિટ). |
| `resend_available_at` | `DATETIME NOT NULL` | રિસેન્ડ કૂલડાઉન સમય (+30 સેકન્ડ). |

#### 14. `product_reports`
| Field | Data Type / Constraints | Description |
|---|---|---|
| `report_id` | `INTEGER (PK AUTOINCREMENT)` | રિપોર્ટ ID. |
| `product_id` | `INTEGER (FK -> products.product_id)` | રિપોર્ટ કરાયેલ પ્રોડક્ટ ID. |
| `reporter_id` | `INTEGER (FK -> users.user_id)` | ફરિયાદ કરનાર વિદ્યાર્થી ID. |
| `reason` | `VARCHAR(100) NOT NULL` | રિપોર્ટનું કારણ. |
| `description` | `TEXT` | વધારાની વિગત. |
| `status` | `VARCHAR(30) DEFAULT 'Pending'` | `Pending`, `Reviewed`, `Resolved`. |
| `admin_action` | `TEXT` | એડમિનની કાર્યવાહી નોંધ. |
| `reviewed_by` | `INTEGER (FK -> users.user_id)` | તપાસ કરનાર એડમિન ID. |
| `created_at` | `DATETIME DEFAULT CURRENT_TIMESTAMP` | રિપોર્ટ તારીખ. |
| `reviewed_at` | `DATETIME` | રિવ્યુ પૂર્ણ થયાનો સમય. |

#### 15. `announcements`
| Field | Data Type / Constraints | Description |
|---|---|---|
| `announcement_id` | `INTEGER (PK AUTOINCREMENT)` | જાહેરાત ID. |
| `title` | `VARCHAR(150) NOT NULL` | જાહેરાતનું શીર્ષક. |
| `description` | `TEXT` | જાહેરાતની વિગત. |
| `image` | `VARCHAR(255)` | જાહેરાત ઇમેજ. |
| `start_date`, `end_date` | `DATE` | પ્રદર્શન અવધિ. |
| `is_published` | `INTEGER DEFAULT 1` | પબ્લિશ્ડ ફ્લેગ. |
| `created_by` | `INTEGER (FK -> users.user_id)` | બનાવનાર એડમિન ID. |
| `created_at` | `DATETIME DEFAULT CURRENT_TIMESTAMP` | બનાવ્યાનો સમય. |

#### 16. `offers`
| Field | Data Type / Constraints | Description |
|---|---|---|
| `offer_id` | `INTEGER (PK AUTOINCREMENT)` | ઓફર ID. |
| `title` | `VARCHAR(150) NOT NULL` | ઓફરનું શીર્ષક. |
| `description` | `TEXT` | ઓફરની વિગત. |
| `discount_type` | `VARCHAR(20) DEFAULT 'percentage'` | `percentage` અથવા `fixed`. |
| `discount_value` | `DECIMAL(10, 2) DEFAULT 0` | ડિસ્કાઉન્ટ મૂલ્ય. |
| `start_date`, `expiry_date` | `DATE` | ઓફર અવધિ. |
| `is_active` | `INTEGER DEFAULT 1` | સક્રિય ફ્લેગ. |
| `created_by` | `INTEGER (FK -> users.user_id)` | બનાવનાર એડમિન ID. |
| `created_at` | `DATETIME DEFAULT CURRENT_TIMESTAMP` | બનાવ્યાનો સમય. |

#### 17. `homepage_banners`
| Field | Data Type / Constraints | Description |
|---|---|---|
| `banner_id` | `INTEGER (PK AUTOINCREMENT)` | બેનર ID. |
| `title` | `VARCHAR(150) NOT NULL` | બેનરનું શીર્ષક. |
| `subtitle` | `TEXT` | પેટા-શીર્ષક. |
| `button_text`, `button_link` | `VARCHAR(60)`, `VARCHAR(255)` | CTA બટન ટેક્સ્ટ અને સુરક્ષિત લિંક. |
| `image` | `VARCHAR(255)` | બેનર ઇમેજ. |
| `display_order` | `INTEGER DEFAULT 1` | પ્રદર્શન ક્રમ. |
| `start_date`, `end_date` | `DATE` | પ્રદર્શન તારીખો. |
| `is_active` | `INTEGER DEFAULT 1` | સક્રિય ફ્લેગ. |
| `created_by` | `INTEGER (FK -> users.user_id)` | બનાવનાર એડમિન ID. |
| `created_at` | `DATETIME DEFAULT CURRENT_TIMESTAMP` | બનાવ્યાનો સમય. |

#### 18. `meetup_locations`
| Field | Data Type / Constraints | Description |
|---|---|---|
| `location_id` | `INTEGER (PK AUTOINCREMENT)` | મીટઅપ લોકેશન ID. |
| `location_name` | `VARCHAR(150) UNIQUE NOT NULL` | મીટઅપ સ્થળનું નામ. |
| `description` | `TEXT` | સ્થળની ઓળખ માટે વર્ણન. |
| `campus_building` | `VARCHAR(120)` | નજીકનું બિલ્ડિંગ / બ્લોક. |
| `is_active` | `INTEGER DEFAULT 1` | ચેકઆઉટમાં ઉપલબ્ધ ફ્લેગ. |
| `created_at` | `DATETIME DEFAULT CURRENT_TIMESTAMP` | બનાવ્યાનો સમય. |

---

<div style="page-break-after: always;"></div>

## 7. Screen Layout and User Manual

### 7.1 Screen Layouts

1. **Login Screen (`/login` – `templates/login.html`):**
   Login Screen દ્વારા Student અને Admin પોતાના College Email અથવા Mobile Number અને Password નો ઉપયોગ કરીને સિસ્ટમમાં લોગિન કરી શકે છે. ચકાસણી થયા પછી યુઝરને તેના રોલ મુજબ Dashboard પર મોકલવામાં આવે છે.
2. **Student Registration & OTP Verification Screen (`/register`, `/verify-otp` – `templates/register.html`, `templates/verify_otp.html`):**
   નવા વિદ્યાર્થીઓ પોતાનું Full Name, College Email, Phone (વૈકલ્પિક), Password અને Confirm Password દાખલ કરે છે. સબમિટ કરતાં જ ઈમેલ પર 6-અંકનો OTP આવે છે, જે `/verify-otp` પર 5 મિનિટમાં વેરિફાય કરવાનો રહે છે.
3. **Home & Explore Products Screen (`/`, `/products` – `templates/index.html`, `templates/products.html`):**
   હોમપેજ પર એક્ટિવ બેનર્સ, કેમ્પસ જાહેરાતો, ઓફર્સ, Official & Featured પ્રોડક્ટ્સ અને Buy/Sell બ્રાન્ચ કાર્ડ્સ દેખાય છે. `/products` પર કીવર્ડ, કેટેગરી, સ્થિતિ, કિંમત રેન્જ અને સોર્ટિંગ ફિલ્ટર્સ મળે છે.
4. **Product Detail Screen (`/product/<pid>` – `templates/product_detail.html`):**
   મલ્ટિ-ફોટો ગેલેરી, કિંમત, સ્થિતિ, સેલરની વિગત, Add to Cart, Wishlist, Chat with Seller, Verified Buyer Reviews અને Report Product સુવિધા આપે છે.
5. **Sell Product Screen (`/add_product` – `templates/add_product.html`):**
   વેચનાર વિદ્યાર્થી વસ્તુનું શીર્ષક, કેટેગરી, સ્થિતિ, કિંમત, વધુમાં વધુ 5 ફોટા અને વર્ણન દાખલ કરીને પ્રોડક્ટ લિસ્ટ કરી શકે છે.
6. **Student Dashboard (`/dashboard` – `templates/dashboard.html`):**
   વિદ્યાર્થીને પોતાના લિસ્ટ કરેલા પ્રોડક્ટ્સ, ઓર્ડર્સ, મળેલા સેલર ઓર્ડર્સ, વિશલિસ્ટ, મેસેજીસ અને Buy/Sell ક્વિક એક્શન કાર્ડ્સ દેખાય છે.
7. **Cart & Checkout (Demo Payment) Screen (`/cart`, `/checkout` – `templates/cart.html`, `templates/checkout.html`):**
   કાર્ટની વસ્તુઓની ગણતરી પછી ચેકઆઉટ પર Approved Campus Meetup Point, Delivery Note અને Demo Payment Method (`UPI`, `Card`, `Net Banking`, `Wallet`) પસંદ કરી શકાય છે.
8. **Order Receipt Screen (`/order/<order_id>` – `templates/order_detail.html`):**
   ઓર્ડર, મીટઅપ પોઇન્ટ, ટ્રાન્ઝેક્શન ID અને ખરીદેલી વસ્તુઓની વિગત સાથે A4 પ્રિન્ટેબલ ડિજિટલ રસીદ દર્શાવે છે.
9. **Admin Control Center Dashboard (`/admin` – `templates/admin/dashboard.html`):**
   એડમિન માટે KPI કાર્ડ્સ, Chart.js ગ્રાફ્સ, યુઝર/પ્રોડક્ટ/કેટેગરી/CMS મેનેજમેન્ટ, પેમેન્ટ લોગ્સ, રિપોર્ટ મોડરેશન અને CSV એક્સપોર્ટ પૂરું પાડે છે.

### 7.2 User Manual

#### Admin User Manual:
1. Admin `/login` સ્ક્રીન પર પોતાનું Email અને Password દાખલ કરીને Login કરે છે.
2. Admin Control Center (`/admin`) ઓપન થાય છે, જ્યાં KPIs અને Chart.js ગ્રાફ્સ જોવા મળે છે.
3. Admin Users (`/admin/users`) માં વિદ્યાર્થીઓના એકાઉન્ટ Active/Deactive કરી શકે છે અને Role બદલી શકે છે.
4. Admin Products (`/admin/products`) અને Categories (`/admin/categories`) માં Official/Featured પ્રોડક્ટ્સ અને કેટેગરી ઉમેરી અથવા અપડેટ કરી શકે છે.
5. Content Management (`/admin/banners`, `/admin/offers-announcements`, `/admin/meetup-locations`) દ્વારા બેનર્સ, ઓફર્સ, જાહેરાતો અને માન્ય મીટઅપ પોઇન્ટ્સ મેનેજ કરે છે.
6. Monitoring (`/admin/orders`, `/admin/payments`, `/admin/reviews`, `/admin/reports`) માં ઓર્ડર્સ, પેમેન્ટ લોગ્સ, રિવ્યુ અને રિપોર્ટ કરેલા લિસ્ટિંગ્સ પર કાર્યવાહી કરે છે તથા CSV રિપોર્ટ ડાઉનલોડ કરી શકે છે.

#### Student (Seller) User Manual:
1. લોગિન થયા પછી **Sell Item** (`/add_product`) પર ક્લિક કરવું.
2. Product Title, Category, Condition, Selling Price, Description અને વધુમાં વધુ 5 ફોટા પસંદ કરી **Verify & Post Listing** પર ક્લિક કરવું.
3. Dashboard અથવા `/product/edit/<pid>` માંથી લિસ્ટિંગની વિગતો સુધારી શકાય છે.
4. ખરીદદારોના પૂછપરછના જવાબ `/messages` માં આપી શકાય છે.
5. **Received Orders** (`/seller/orders`) માં જઈને આવેલા ઓર્ડર્સ અને મીટઅપ પોઇન્ટ જોઈને ઓર્ડર સ્ટેટસ (`Confirmed` -> `In Progress` -> `Delivered`) અપડેટ કરી શકાય છે.

#### Student (Buyer) User Manual:
1. નવા Student એ સૌપ્રથમ `/register` પર પોતાની વિગતો દાખલ કરી `/verify-otp` પર 6-અંકનો Email OTP વેરિફાય કરવો.
2. ત્યારબાદ Email/Phone અને Password વડે `/login` કરવું.
3. `/products` પર સર્ચ અને ફિલ્ટર્સનો ઉપયોગ કરીને જરૂરી વસ્તુ પસંદ કરવી.
4. Product Detail પેજ પર વિગતો, ફોટા અને રિવ્યુ જોઈને જરૂર જણાય તો સેલર સાથે ચેટ કરવી અથવા **Add to Cart** / **Wishlist** કરવું.
5. `/cart` માંથી **Proceed to Checkout** (`/checkout`) પર જઈને Approved Campus Meetup Point અને Demo Payment Method (`UPI`, `Card`, `Net Banking`, `Wallet`) પસંદ કરીને **Pay Now** પર ક્લિક કરવું.
6. ચુકવણી સફળ થતાં જ `/payment/success/<tx_id>` અને `/order/<order_id>` પરથી A4 પ્રિન્ટેબલ ઓર્ડર રસીદ મેળવી/ડાઉનલોડ કરી શકાય છે.
7. વસ્તુ મળ્યા પછી બાયર Product Detail પેજ પર Verified Buyer Review આપી શકે છે.

---

<div style="page-break-after: always;"></div>

## 8. Reports (Output Design)

1. **Printable Official Order Receipt (`/order/<order_id>` – `templates/order_detail.html`):**
   `@media print` (A4 સાઈઝ) સ્ટાઇલિંગ અને **Print / Save PDF Receipt** બટન સાથેની સત્તાવાર રસીદ, જેમાં Order ID, Transaction ID, Meetup Point, ખરીદેલી વસ્તુઓ, સેલરનું નામ અને Grand Total દર્શાવવામાં આવે છે.
2. **Payment Confirmation & Failure Reports (`/payment/success/<tx_id>`, `/payment/failed/<tx_id>`):**
   સફળ પેમેન્ટ પર Transaction ID (`TXN-CM-...`), પદ્ધતિ, રકમ અને રસીદ લિંક દર્શાવે છે; નિષ્ફળ પેમેન્ટ પર `failure_reason` અને Cart સુરક્ષિત રાખી **Retry Checkout** વિકલ્પ આપે છે.
3. **Admin Control Center Analytics Dashboard (`/admin` – `templates/admin/dashboard.html`):**
   6 રિયલ-ટાઇમ KPI કાર્ડ્સ (Students, Products, Orders, Payments, Net Revenue, Open Reports) અને 3 Chart.js ગ્રાફ્સ (Category Distribution Bar Chart, Active vs Cancelled Orders Doughnut, Payment Success vs Failure Doughnut).
4. **Admin Exportable Orders CSV Report (`/admin/export/orders-csv`):**
   `collegemarket_orders_report.csv` ફાઇલમાં તમામ ઓર્ડર્સ અને પેમેન્ટની 15 કોલમની માહિતી `_csv_safe()` ફોર્મ્યુલા-ઇન્જેક્શન સુરક્ષા સાથે એક્સપોર્ટ થાય છે.
5. **Admin Audit & Moderation Reports (`/admin/orders`, `/admin/payments`, `/admin/reports`, `/admin/reviews`):**
   ઓર્ડર ફિલ્ટરિંગ, Demo Payment ટ્રાન્ઝેક્શન ઓડિટ લોગ્સ, રિપોર્ટ કરેલા લિસ્ટિંગ્સની ક્યુ અને રિવ્યુ મોડરેશન ટેબલ.
6. **Student Orders & Seller Received Orders Reports (`/orders`, `/seller/orders`):**
   ખરીદદારની ખરીદી હિસ્ટ્રી અને સેલરને મળેલા ઓર્ડર્સનો સંપૂર્ણ અહેવાલ.

---

<div style="page-break-after: always;"></div>

## 9. Test Cases

નીચેના ટેસ્ટ કેસો પ્રોજેક્ટની ઓટોમેટેડ `unittest` ફાઇલો (`test_marketplace.py`, `test_otp_verification.py`, `test_features_and_security.py` — કુલ 59 ટેસ્ટ મેથડ્સ) પર ચલાવીને **Pass** થયેલા ચકાસવામાં આવ્યા છે (`Ran 59 tests in 21.059s OK`):

| TC ID | Test Scenario | Input / Action | Expected Result | Status |
|---|---|---|---|---|
| **TC-01** | Schema & Foreign Keys | `init_db()` દ્વારા ડેટાબેઝ ઇનિશિયલાઇઝ કરવો. | તમામ ટેબલ્સ `PRAGMA foreign_keys = ON` સાથે બને. | Pass |
| **TC-02** | Student Registration & OTP | `POST /register` પર સાચી વિગતો દાખલ કરવી. | 6-અંકનો OTP હેશ થઈ `email_otp` માં સેવ થાય અને `/verify-otp` પર રીડાયરેક્ટ થાય. | Pass |
| **TC-03** | OTP Brute-Force Lock | `/verify-otp` પર સતત 5 વખત ખોટો OTP દાખલ કરવો. | 5 નિષ્ફળ પ્રયાસો પછી OTP અને સેશન અમાન્ય થાય. | Pass |
| **TC-04** | Role-Based Login & Security | `POST /register` માં `role=Admin` મોકલવું / `POST /login` કરવું. | જાહેર રજીસ્ટ્રેશન ફક્ત `Student` રોલથી જ થાય; વેરિફાઇડ યુઝર ડેશબોર્ડ પર જાય. | Pass |
| **TC-05** | CSRF Protection | CSRF Token વગર mutating `POST` Request મોકલવી. | સિસ્ટમ Request Reject કરે અને HTTP `400 Bad Request` આપે. | Pass |
| **TC-06** | Sell Branch Listing | `POST /add_product` પર પ્રોડક્ટ વિગતો અને ફોટા અપલોડ કરવા. | `products` માં `available` સ્ટેટસ સાથે અને `product_images` માં ફોટા સેવ થાય. | Pass |
| **TC-07** | Atomic Checkout & Demo Pay | `/checkout` પર Meetup Point અને Demo Payment (UPI/Card/NB/Wallet) સબમિટ કરવું. | `orders` બને, યુનિક `TXN-CM-...` જનરેટ થાય, પ્રોડક્ટ `sold` થાય અને કાર્ટ ખાલી થાય. | Pass |
| **TC-08** | Duplicate Checkout Prevention | જૂના `checkout_nonce` વડે ફરી સબમિટ કરવાનો પ્રયાસ. | ડુપ્લીકેટ ઓર્ડર બનતો નથી અને સુરક્ષિત રીતે બ્લોક થાય છે. | Pass |
| **TC-09** | Verified Buyer Review | પ્રોડક્ટ ખરીદ્યા વગર vs ખરીદ્યા પછી રિવ્યુ સબમિટ કરવો. | ફક્ત ખરીદનારને જ 1–5 સ્ટાર રિવ્યુ સેવ કરવા દેવાય. | Pass |
| **TC-10** | Admin CSV Formula Safety | ખરીદદારનું નામ `=CMD()` રાખી `/admin/export/orders-csv` એક્સપોર્ટ કરવું. | `_csv_safe()` દ્વારા જોખમી પ્રિફિક્સ એસ્કેપ (`'=CMD()`) થઈ સુરક્ષિત CSV મળે. | Pass |

---

<div style="page-break-after: always;"></div>

## 10. Conclusion & Limitations of System

### નિષ્કર્ષ (Conclusion)
**“CollegeMarket – Digital Marketplace for College Students”** પ્રોજેક્ટ સફળતાપૂર્વક ડિઝાઇન, ડેવલપ અને ટેસ્ટ કરવામાં આવ્યો છે. આ સિસ્ટમ કૉલેજ કેમ્પસમાં ચાલતી પરંપરાગત અસંગઠિત મેન્યુઅલ લે-વેચની તમામ ખામીઓ દૂર કરીને એક ઝડપી, પારદર્શક, સુરક્ષિત અને વિદ્યાર્થી-કેન્દ્રિત પ્લેટફોર્મ પૂરું પાડે છે. Python Flask, SQLite3, Bootstrap 5, Chart.js અને Email OTP, CSRF, Werkzeug Hashing તથા Atomic Transactions જેવા સુરક્ષા પગલાંના સમન્વયથી Student (Buyer/Seller) અને Admin બંને માટે અસરકારક અનુભવ પ્રાપ્ત થાય છે.

### સિસ્ટમની મર્યાદાઓ (Limitations of System)
1. હાલના તબક્કામાં પેમેન્ટ પ્રક્રિયા **Simulated Demo Payment** મોડમાં કાર્ય કરે છે; વાસ્તવિક બેંક કે Razorpay/Stripe ગેટવે દ્વારા ઓનલાઇન નાણાં ટ્રાન્સફર થતાં નથી.
2. Email OTP મોકલવા માટે ઇન્ટરનેટ કનેક્શન અને માન્ય SMTP (જેમ કે Gmail App Password) કોન્ફિગરેશન જરૂરી છે (ટેસ્ટ મોડ સિવાય).
3. દરેક સેકન્ડ-હેન્ડ પ્રોડક્ટ સામાન્ય રીતે સિંગલ-યુનિટ હોવાથી ઓર્ડર કન્ફર્મ થતાં જ તે `sold` તરીકે ચિહ્નિત થાય છે.
4. આ પ્લેટફોર્મ નિર્ધારિત એક કૉલેજ કેમ્પસના મીટઅપ પોઇન્ટ્સ પર આધારિત છે; બહારની કૂરિયર ડિલિવરી ટ્રેકિંગ સામેલ નથી.

---

<div style="page-break-after: always;"></div>

## 11. Future Enhancement / Scope

1. **વાસ્તવિક પેમેન્ટ ગેટવે ઇન્ટિગ્રેશન (Live Payment Gateway):**
   ભવિષ્યમાં Simulated Demo Payment ની જગ્યાએ Razorpay, Cashfree અથવા UPI Intent API જોડીને વાસ્તવિક અને સુરક્ષિત ઓનલાઇન ચુકવણી તથા ઓટોમેટેડ રિફંડ સુવિધા ઉમેરી શકાય છે.
2. **Android અને iOS Mobile Application:**
   વિદ્યાર્થીઓ મોબાઇલ ફોનથી સરળતાથી પ્રોડક્ટ ફોટા અપલોડ કરી શકે, ચેટ મેસેજ અને ઓર્ડર અપડેટ્સના Push Notifications મેળવી શકે તે માટે ડેડિકેટેડ મોબાઇલ એપ્લિકેશન વિકસાવી શકાય છે.
3. **મલ્ટિ-કૉલેજ નેટવર્ક અને યુનિવર્સિટી SSO:**
   વિવિધ વિભાગો અને સંલગ્ન કૉલેજોના વિદ્યાર્થીઓ એક જ યુનિવર્સિટી નેટવર્કમાં સુરક્ષિત રીતે જોડાઈ શકે તે માટે Campus/College Filter અને કૉલેજ ERP/SSO લોગિન ઉમેરી શકાય છે.
4. **AI આધારિત કિંમત સૂચન અને સ્માર્ટ રિકમેન્ડેશન:**
   પ્રોડક્ટની સ્થિતિ અને કેટેગરીના આધારે વ્યાજબી કિંમત સૂચવવા તથા વિદ્યાર્થીના કોર્સ/સેમેસ્ટર મુજબ પુસ્તકો અને સાધનો રિકમેન્ડ કરવા AI/ML મોડેલ ઉમેરી શકાય છે.
5. **Multi-Language Support:**
   વિદ્યાર્થીઓની સુવિધા માટે Gujarati, Hindi અને English ભાષામાં ઇન્ટરફેસ સ્વિચ કરવાની સુવિધા ઉમેરી શકાય છે.

---

<div style="page-break-after: always;"></div>

## 12. References / Bibliography & Glossary

### References / Bibliography
1. **Flask Official Documentation – Pallets Projects**  
   https://flask.palletsprojects.com/
2. **SQLite Official Documentation**  
   https://www.sqlite.org/docs.html
3. **Bootstrap 5.3 Documentation**  
   https://getbootstrap.com/docs/5.3/
4. **Werkzeug Security & Utilities Documentation**  
   https://werkzeug.palletsprojects.com/
5. **Flask-WTF CSRF Protection Documentation**  
   https://flask-wtf.readthedocs.io/
6. **Chart.js 4.x Documentation**  
   https://www.chartjs.org/docs/latest/
7. **Pillow (PIL Fork) Documentation**  
   https://pillow.readthedocs.io/
8. **Python `smtplib` – SMTP Protocol Client**  
   https://docs.python.org/3/library/smtplib.html

### Glossary (શબ્દકોશ)
- **P2P (Peer-to-Peer):** બે વિદ્યાર્થીઓ (ખરીદદાર અને વેચનાર) વચ્ચે કોઈ વચેટિયા વિના સીધી લે-વેચ.
- **OTP (One-Time Password):** ઓળખ ચકાસણી માટે ઈમેલ પર મોકલાતો 6-અંકનો અસ્થાયી સુરક્ષા કોડ.
- **RBAC (Role-Based Access Control):** યુઝરના રોલ (`Student` અથવા `Admin`) મુજબ સિસ્ટમના અધિકારોનું નિયંત્રણ.
- **CSRF (Cross-Site Request Forgery):** અનધિકૃત ફોર્મ સબમિશન અટકાવવા વપરાતો Flask-WTF સિક્યુરિટી ટોકન.
- **Atomic Transaction (`BEGIN IMMEDIATE`):** ડેટાબેઝમાં ઓર્ડર, પેમેન્ટ અને પ્રોડક્ટ સ્ટેટસ અપડેટ એકસાથે સફળ થાય અથવા ભૂલ આવે તો સંપૂર્ણ રોલબેક થાય તેવી પ્રક્રિયા.
- **CMS (Content Management System):** એડમિન દ્વારા હોમપેજ બેનર્સ, ઓફર્સ, જાહેરાતો અને મીટઅપ લોકેશનનું સંચાલન.
