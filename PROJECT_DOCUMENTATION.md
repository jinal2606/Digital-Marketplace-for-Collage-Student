# પ્રોજેક્ટ દસ્તાવેજીકરણ (Project Documentation)
## Digital Marketplace for College Students (**CollegeMarket**)

---

## અનુક્રમણિકા (Table of Contents)

- **1.** પરિયોજના પરિચય (Project Introduction) – *ગુજરાતી*
- **2.** હાલની સિસ્ટમ (Existing System) – *ગુજરાતી*
- **4.1** સિસ્ટમ ફ્લો ચાર્ટ (Existing System Flow Chart & Manual Data Flow)
- **5.** હાલની સિસ્ટમની સમસ્યાઓ (Problems in Existing System) – *ગુજરાતી*
- **6.** નવી સિસ્ટમની જરૂરિયાત (Need for New System) – *ગુજરાતી*
- **7.** સૂચિત સિસ્ટમ – Proposed System
  - **7.1** ઉદ્દેશ્યો (Objectives) – *ગુજરાતી*
  - **7.2** પ્રોજેક્ટનો અવકાશ (Scope) – *ગુજરાતી*
  - **7.3** System Features
    - New System (ગુજરાતી): Stakeholders/Users, Basic Modules/Subsystems, Functionality, Algorithms
    - Development Environment (Hardware & Software Environment)
    - DFD / UML Diagrams (DFD Level 0 & Level 1, Use Case, Class Diagram, Activity Diagram, Sequence Diagram)
    - ERD (Entity-Relationship Diagram)
    - Data Dictionary / Data Design
- **8.** Screen Layout and User Manual (Data Entry Screens with Descriptions)
- **9.** Reports (Output Design)
- **10.** Test Cases

---

<div style="page-break-after: always;"></div>

## 1. પરિયોજના પરિચય (Project Introduction)

**પરિયોજનાનું નામ:** Digital Marketplace for College Students (**CollegeMarket**)

આજના ડિજિટલ યુગમાં કૉલેજ અને યુનિવર્સિટીના વિદ્યાર્થીઓને તેમના અભ્યાસકાળ દરમિયાન દર સેમેસ્ટરે નવાં પાઠ્યપુસ્તકો, રેફરન્સ બુક્સ, સાયન્ટિફિક કેલ્ક્યુલેટર, એન્જિનિયરિંગ ડ્રોઇંગ કિટ (Mini Drafter), લેબોરેટરીના સાધનો (Multimeter, Arduino Kit, Lab Coat), સ્ટેશનરી, સ્પોર્ટ્સના સાધનો તથા કૉલેજ યુનિફોર્મ/હુડી જેવી વસ્તુઓની જરૂર પડે છે. મોટાભાગે આ વસ્તુઓ માત્ર એક કે બે સેમેસ્ટર પૂરતી જ ઉપયોગમાં આવે છે અને ત્યારબાદ સિનિયર વિદ્યાર્થીઓ પાસે વણવપરાયેલી પડી રહે છે, જ્યારે બીજી બાજુ જુનિયર વિદ્યાર્થીઓને તે જ વસ્તુઓ બજારમાંથી ઊંચી કિંમતે નવી ખરીદવી પડે છે.

**Digital Marketplace for College Students (CollegeMarket)** એ કૉલેજના વિદ્યાર્થીઓ માટે ખાસ તૈયાર કરવામાં આવેલ એક સુરક્ષિત, વિશ્વસનીય અને યુઝર-ફ્રેન્ડલી **Peer-to-Peer (P2P) વેબ-આધારિત ડિજિટલ માર્કેટપ્લેસ** છે. આ પ્લેટફોર્મ એક જ કૉલેજ કેમ્પસના વિદ્યાર્થીઓને વપરાયેલી કે નવી શૈક્ષણિક અને વ્યક્તિગત વસ્તુઓ સીધી રીતે એકબીજા સાથે ખરીદવા અને વેચવા માટે એક કેન્દ્રિય ડિજિટલ માધ્યમ પૂરું પાડે છે.

આ પ્રોજેક્ટ Python ના **Flask** વેબ ફ્રેમવર્ક અને **SQLite** રિલેશનલ ડેટાબેઝના ઉપયોગથી વિકસાવવામાં આવ્યો છે. ફ્રન્ટએન્ડ ડિઝાઇન માટે Bootstrap 5, FontAwesome 6, Poppins ટાઇપોગ્રાફી અને આધુનિક **Aurora Flow Design System** નો ઉપયોગ કરવામાં આવ્યો છે, જે મોબાઇલ અને ડેસ્કટોપ બંને પર ઉત્તમ અનુભવ આપે છે.

સિસ્ટમમાં સુરક્ષા અને વિશ્વસનીયતા માટે **6-અંકના Email OTP Verification** દ્વારા જ વિદ્યાર્થીઓનું રજીસ્ટ્રેશન અને પાસવર્ડ રીસેટ થાય છે, જેથી માત્ર સાચા અને પ્રમાણિત વિદ્યાર્થીઓ જ આ પ્લેટફોર્મનો ઉપયોગ કરી શકે. વિદ્યાર્થીઓ સરળતાથી પોતાની વસ્તુના વધુમાં વધુ 5 ફોટા, કેટેગરી, સ્થિતિ (New, Like New, Good, Fair) અને કિંમત સાથે લિસ્ટિંગ મૂકી શકે છે (Sell Branch), તેમજ ખરીદદારો કેટેગરી, કિંમત, સ્થિતિ અને કીવર્ડ દ્વારા વસ્તુઓ શોધી શકે છે (Buy Branch), વિશલિસ્ટમાં સાચવી શકે છે, કાર્ટમાં ઉમેરી શકે છે અને **Simulated Demo Payment** (UPI, Card, Net Banking, Wallet) દ્વારા ઓર્ડર કન્ફર્મ કરી શકે છે.

વધુમાં, વિદ્યાર્થીઓ વચ્ચે ભાવતાલ કે વસ્તુ અંગેની પૂછપરછ માટે **Live Direct Messaging (Chat)** સુવિધા, ખરીદેલી વસ્તુ પર **Verified Buyer Reviews & Ratings**, શંકાસ્પદ લિસ્ટિંગ સામે **Product Reporting**, કૉલેજ કેમ્પસના નિર્ધારિત **Approved Campus Meetup Points** પર સુરક્ષિત હેન્ડઓવર, અને **Printable Official Order Receipt** જેવી સુવિધાઓ ઉપલબ્ધ છે. સમગ્ર સિસ્ટમના સંચાલન અને નિયંત્રણ માટે એક શક્તિશાળી **Campus Admin Control Center** પણ આપવામાં આવ્યું છે, જ્યાં એડમિન યુઝર્સ, પ્રોડક્ટ્સ, કેટેગરી, ઓર્ડર્સ, પેમેન્ટ લોગ્સ, રિપોર્ટ્સ, ઓફર્સ, બેનર્સ, મીટઅપ લોકેશન તેમજ **Chart.js એનાલિટિક્સ** અને **CSV રિપોર્ટ એક્સપોર્ટ**નું સંચાલન કરી શકે છે.

---

<div style="page-break-after: always;"></div>

## 2. હાલની સિસ્ટમ (Existing System)

હાલમાં કૉલેજ કેમ્પસમાં વિદ્યાર્થીઓ વચ્ચે વપરાયેલી શૈક્ષણિક વસ્તુઓ (જેમ કે જૂનાં પાઠ્યપુસ્તકો, સાયન્ટિફિક કેલ્ક્યુલેટર, ડ્રોઇંગ ટૂલ્સ, લેબ કોટ, પ્રોજેક્ટ કિટ્સ, ઇલેક્ટ્રોનિક્સ વગેરે) ની લે-વેચ માટે **કોઈ પણ પ્રકારની સમર્પિત ડિજિટલ કે સોફ્ટવેર સિસ્ટમ અસ્તિત્વમાં નથી**. આ તમામ કાર્ય સંપૂર્ણપણે **મેન્યુઅલ (Manual)** અને અસંગઠિત રીતે કરવામાં આવે છે.

હાલની મેન્યુઅલ પ્રક્રિયા મુખ્યત્વે નીચે મુજબના તબક્કાઓમાં ચાલે છે:

1. **મૌખિક સંપર્ક અને વ્યક્તિગત પૂછપરછ (Word-of-Mouth):**
   જ્યારે કોઈ વિદ્યાર્થી (Senior) પોતાનું સેમેસ્ટર પૂરું થયા બાદ પુસ્તકો કે સાધનો વેચવા માંગે છે, ત્યારે તે પોતાના મિત્રો, રૂમમેટ્સ કે હોસ્ટેલના પરિચિતોને મૌખિક રીતે જણાવે છે. તેવી જ રીતે, નવા વિદ્યાર્થીઓ (Juniors) વસ્તુ ખરીદવા માટે સિનિયર્સના હોસ્ટેલ રૂમ કે ક્લાસમાં જઈને પૂછપરછ કરે છે.

2. **અનૌપચારિક WhatsApp / Telegram ગ્રુપ્સ અને નોટિસ બોર્ડ:**
   ઘણા વિદ્યાર્થીઓ કૉલેજના બિનસત્તાવાર WhatsApp ગ્રુપ્સ, ડિપાર્ટમેન્ટ ગ્રુપ્સ કે હોસ્ટેલના નોટિસ બોર્ડ પર હાથથી લખેલી ચિઠ્ઠી કે ટેક્સ્ટ મેસેજ મૂકીને વસ્તુ વેચવાનો પ્રયાસ કરે છે. આ ગ્રુપ્સમાં રોજના સેંકડો અન્ય મેસેજ આવતા હોવાથી વેચાણની માહિતી થોડા જ કલાકોમાં ઉપર જતી રહે છે અને મોટાભાગના જરૂરિયાતમંદ વિદ્યાર્થીઓ સુધી પહોંચતી નથી.

3. **વસ્તુની વિગતો અને ફોટાની અલગ-અલગ આપ-લે:**
   નોટિસ કે મેસેજ વાંચ્યા પછી રસ ધરાવતા વિદ્યાર્થીઓ વ્યક્તિગત રીતે ફોન કોલ કે મેસેજ કરીને વસ્તુની કિંમત, સ્થિતિ (Condition) અને ફોટા માંગે છે. વેચનાર વિદ્યાર્થીએ દરેક પૂછપરછ કરનારને વારંવાર એક જ ફોટા અને માહિતી મોકલવી પડે છે. વસ્તુ વેચાઈ ગયા પછી પણ જૂના મેસેજ ગ્રુપમાં રહેતા હોવાથી અન્ય વિદ્યાર્થીઓના ફોન કે મેસેજ આવતા જ રહે છે.

4. **મેન્યુઅલ ભાવતાલ અને મુલાકાતનું આયોજન:**
   ખરીદદાર અને વેચનાર ફોન અથવા રૂબરૂ મુલાકાત દ્વારા કિંમત નક્કી કરે છે અને કેમ્પસમાં ગમે તે સમયે અને ગમે તે જગ્યાએ મળવાનું નક્કી કરે છે. ઘણી વખત સમયના અભાવે કે સંકલનના અભાવે મુલાકાત રદ થાય છે.

5. **રોકડ વ્યવહાર અને રેકોર્ડનો અભાવ:**
   વસ્તુનું હેન્ડઓવર અને ચુકવણી સંપૂર્ણપણે રોકડ (Cash) અથવા વ્યક્તિગત UPI દ્વારા કોઈ પણ સત્તાવાર નોંધ કે રસીદ વગર કરવામાં આવે છે. આ વ્યવહારનો કોઈ લેખિત કે ડિજિટલ પુરાવો રહેતો નથી, કે ન તો કૉલેજ પ્રશાસન પાસે આવી લે-વેચનું કોઈ નિયંત્રણ હોય છે.

આમ, હાલની મેન્યુઅલ સિસ્ટમ સંપૂર્ણપણે અવ્યવસ્થિત, સમય માંગી લેતી અને વિશ્વસનીયતાના અભાવથી ભરેલી છે.

---

<div style="page-break-after: always;"></div>

## 4.1 સિસ્ટમ ફ્લો ચાર્ટ (Existing System Flow Chart)

નીચેનો ફ્લો ચાર્ટ હાલની **મેન્યુઅલ (Manual) સિસ્ટમ**માં વેચનાર (Seller) અને ખરીદદાર (Buyer) વચ્ચે થતી સમગ્ર પ્રક્રિયા અને મેન્યુઅલ ડેટા ફ્લો દર્શાવે છે:

```mermaid
flowchart TD
    Start(["Start: Manual Campus Buy / Sell Process"]) --> Role{"Student Role?"}

    %% Manual Seller Flow
    Role -->|"Seller (Senior Student)"| S1["Write product info manually or tell friends"]
    S1 --> S2["Post on Notice Board or WhatsApp Group"]
    S2 --> S3["Wait for random phone calls or messages"]
    S3 --> S4{"Interested Buyer Found?"}
    S4 -->|"No (Post buried / unnoticed)"| S5["Item remains unused / unsold in hostel"]
    S5 --> EndNode(["End"])
    S4 -->|"Yes"| S6["Manually share photos and price to each caller"]
    S6 --> S7["Negotiate price manually via call or chat"]

    %% Manual Buyer Flow
    Role -->|"Buyer (Junior Student)"| B1["Ask seniors manually or scroll old chat groups"]
    B1 --> B2{"Required Item Found?"}
    B2 -->|"No"| B3["Forced to buy expensive new item from market"]
    B3 --> EndNode
    B2 -->|"Yes"| B4["Contact seller personally via phone or WhatsApp"]
    B4 --> B5["Request item condition, photos and price manually"]
    B5 --> S7

    %% Manual Handover
    S7 --> M1{"Price & Random Meetup Agreed?"}
    M1 -->|"No"| S3
    M1 -->|"Yes"| M2["Meet at unverified campus spot"]
    M2 --> M3["Check item physically & pay Cash manually"]
    M3 --> M4["No Digital Receipt, No Order History, No Review, No Admin Record"]
    M4 --> EndNode
```

### હાલની મેન્યુઅલ સિસ્ટમનો ડેટા ફ્લો (Manual Data Flow Summary)
1. **Seller -> Notice Board / WhatsApp / Friends:** વસ્તુનું નામ, અંદાજિત કિંમત અને ફોન નંબર અસંગઠિત ટેક્સ્ટ સ્વરૂપે પ્રસારિત થાય છે.
2. **Notice Board / Chat Group -> Buyer:** ખરીદદારને કોઈ ફિલ્ટર કે સર્ચ વગર મેન્યુઅલી માહિતી શોધવી પડે છે.
3. **Buyer <-> Seller (Phone / Physical Meet):** ફોટા, સ્થિતિ, ભાવતાલ અને મળવાની જગ્યાની આપ-લે મૌખિક કે વ્યક્તિગત મેસેજથી થાય છે.
4. **Transaction Output:** કોઈ પણ ડેટાબેઝ, ઓર્ડર આઈડી, ટ્રાન્ઝેક્શન આઈડી, રસીદ કે એડમિન ઓડિટ વગર વ્યવહાર પૂરો થાય છે.

---

<div style="page-break-after: always;"></div>

## 5. હાલની સિસ્ટમની સમસ્યાઓ (Problems in Existing System)

હાલની મેન્યુઅલ વ્યવસ્થામાં વિદ્યાર્થીઓ અને કૉલેજ પ્રશાસનને નીચે મુજબની ગંભીર સમસ્યાઓનો સામનો કરવો પડે છે:

1. **કેન્દ્રિય પ્લેટફોર્મ અને સર્ચ સુવિધાનો અભાવ (Lack of Centralized System & Search):**
   તમામ માહિતી અલગ-અલગ WhatsApp ગ્રુપ્સ, નોટિસ બોર્ડ અને મિત્રો પૂરતી મર્યાદિત હોવાથી કોઈ એક જગ્યાએ ઉપલબ્ધ વસ્તુઓની યાદી જોવા મળતી નથી. વિદ્યાર્થીઓ કેટેગરી (જેમ કે Books, Electronics, Lab Equipment), કિંમત કે વસ્તુની સ્થિતિ પ્રમાણે ફિલ્ટર કે સર્ચ કરી શકતા નથી.

2. **ઓળખની ચકાસણી અને વિશ્વસનીયતાનો અભાવ (Lack of Identity Verification & Trust):**
   બિનસત્તાવાર ગ્રુપ્સ કે નોટિસમાં બહારની વ્યક્તિઓ અથવા નકલી/સ્પામ માહિતી હોવાની શક્યતા રહે છે. કૉલેજ ઈમેલ OTP જેવી કોઈ પ્રમાણિત ચકાસણી ન હોવાથી ખરીદદાર અને વેચનાર વચ્ચે વિશ્વાસનો અભાવ રહે છે.

3. **સમય અને શ્રમનો ભારે વ્યય (High Wastage of Time & Effort):**
   વેચનાર વિદ્યાર્થીએ દરેક રસ ધરાવતા વ્યક્તિને વારંવાર ફોટા, ભાવ અને વિગતો મોકલવી પડે છે. વસ્તુ વેચાઈ ગયા પછી પણ 'Available' કે 'Sold' સ્ટેટસ અપડેટ ન થવાને કારણે અઠવાડિયાઓ સુધી ફોન અને મેસેજ આવતા રહે છે.

4. **વ્યવહાર અને ચુકવણીનો કોઈ રેકોર્ડ કે રસીદ નહીં (No Transaction Records or Receipts):**
   રોકડ કે અનૌપચારિક ચુકવણીમાં કોઈ ઓર્ડર નંબર, ટ્રાન્ઝેક્શન આઈડી કે ડિજિટલ રસીદ મળતી નથી. ભવિષ્યમાં કોઈ વિવાદ ઊભો થાય તો ખરીદદાર કે વેચનાર પાસે કોઈ પુરાવો હોતો નથી.

5. **નિર્ધારિત અને સુરક્ષિત મીટઅપ સ્થળોનો અભાવ (No Approved Meetup Points):**
   ખરીદદાર અને વેચનાર ગમે તે અસુરક્ષિત કે અસુવિધાજનક જગ્યાએ મળવાનું નક્કી કરે છે. કૉલેજ દ્વારા માન્ય સુરક્ષિત કેમ્પસ મીટઅપ પોઇન્ટ્સની કોઈ વ્યવસ્થા હોતી નથી.

6. **વસ્તુની ગુણવત્તા, રિવ્યુ અને ફરિયાદ નિવારણનો અભાવ (No Reviews & Moderation System):**
   મેન્યુઅલ સિસ્ટમમાં અગાઉના ખરીદદારોના રેટિંગ કે રિવ્યુ જોવાની કોઈ વ્યવસ્થા નથી. જો કોઈ વ્યક્તિ નકલી, ખામીયુક્ત કે પ્રતિબંધિત વસ્તુ વેચવાનો પ્રયાસ કરે, તો તેની સામે રિપોર્ટ કરવાની કે એડમિન દ્વારા તેને બ્લોક કરવાની કોઈ પદ્ધતિ નથી.

7. **શૈક્ષણિક સંસાધનોનો બગાડ અને આર્થિક નુકસાન (Waste of Resources & Financial Burden):**
   યોગ્ય સંપર્ક ન મળવાને કારણે સિનિયર વિદ્યાર્થીઓ પાસે સારી હાલતમાં રહેલાં પુસ્તકો અને મોંઘા સાધનો પસ્તીમાં જાય છે અથવા પડ્યાં રહે છે, જ્યારે જુનિયર વિદ્યાર્થીઓને મોંઘી કિંમતે નવી વસ્તુઓ ખરીદવી પડે છે.

---

<div style="page-break-after: always;"></div>

## 6. નવી સિસ્ટમની જરૂરિયાત (Need for New System)

હાલની મેન્યુઅલ સિસ્ટમમાં આવતી ઉપરોક્ત તમામ સમસ્યાઓને દૂર કરવા અને કૉલેજના વિદ્યાર્થીઓને આધુનિક, ઝડપી તથા સુરક્ષિત અનુભવ આપવા માટે **Digital Marketplace for College Students (CollegeMarket)** જેવી નવી વેબ-આધારિત સિસ્ટમની તાતી જરૂરિયાત છે:

1. **24×7 કેન્દ્રિય ડિજિટલ પ્લેટફોર્મ:**
   દરેક વિદ્યાર્થી ગમે ત્યારે અને ગમે ત્યાંથી મોબાઇલ કે લેપટોપ દ્વારા કૉલેજમાં ઉપલબ્ધ તમામ વસ્તુઓ એક જ જગ્યાએ જોઈ શકે અને પોતાની વસ્તુ વેચાણ માટે મૂકી શકે તેવી વ્યવસ્થા જરૂરી છે.

2. **પ્રમાણિત વિદ્યાર્થી સમુદાય (Verified Campus Community):**
   ફેક એકાઉન્ટ્સ અને બહારના તત્ત્વોને રોકવા માટે **Email OTP Verification** ફરજિયાત હોય તેવી સિસ્ટમ જરૂરી છે, જેથી માત્ર કૉલેજના અધિકૃત વિદ્યાર્થીઓ જ જોડાઈ શકે.

3. **ઝડપી સર્ચ, ફિલ્ટરિંગ અને સ્ટોક સ્ટેટસ અપડેટ:**
   વિદ્યાર્થીઓ કેટેગરી, કીવર્ડ, કિંમતની રેન્જ, વસ્તુની સ્થિતિ અને સેલરના પ્રકાર (Student vs Official Store) મુજબ સેકન્ડોમાં વસ્તુ શોધી શકે, અને ખરીદી પૂર્ણ થતાં જ વસ્તુનું સ્ટેટસ આપમેળે `available` માંથી `sold` થઈ જાય તેવી ઓટોમેટેડ સિસ્ટમ જરૂરી છે.

4. **સંકલિત કાર્ટ, સુરક્ષિત ચેકઆઉટ અને ડિજિટલ રસીદ:**
   વિદ્યાર્થીઓ એકથી વધુ વસ્તુઓ કાર્ટમાં ઉમેરી શકે, માન્ય કેમ્પસ મીટઅપ પોઇન્ટ પસંદ કરી શકે, વિવિધ પેમેન્ટ વિકલ્પો (Demo UPI, Card, Net Banking, Wallet) નો ઉપયોગ કરી શકે અને તાત્કાલિક **Printable Official Order Receipt** મેળવી શકે તે જરૂરી છે.

5. **બિલ્ટ-ઇન ચેટ અને વેરિફાઇડ રિવ્યુ સિસ્ટમ:**
   અજાણ્યા લોકોને પર્સનલ મોબાઇલ નંબર આપ્યા વગર જ પ્લેટફોર્મની અંદર **Product-Context Direct Chat** થઈ શકે અને માત્ર વાસ્તવિક ખરીદદારો જ રિવ્યુ/રેટિંગ આપી શકે તેવી પારદર્શક વ્યવસ્થાની જરૂર છે.

6. **એડમિન મોડરેશન, રિપોર્ટિંગ અને એનાલિટિક્સ:**
   શંકાસ્પદ લિસ્ટિંગ પર નજર રાખવા, વિદ્યાર્થીઓની ફરિયાદો (Reports) ઉકેલવા, કેમ્પસ જાહેરાતો/ઓફર્સ પ્રકાશિત કરવા અને તમામ ઓર્ડર તથા પેમેન્ટના રિપોર્ટ્સ (Charts & CSV) મેળવવા માટે સમર્પિત એડમિન પેનલ અત્યંત આવશ્યક છે.

---

<div style="page-break-after: always;"></div>

## 7. સૂચિત સિસ્ટમ – Proposed System

### 7.1 ઉદ્દેશ્યો (Objectives)

**CollegeMarket (Digital Marketplace for College Students)** સિસ્ટમના મુખ્ય ઉદ્દેશ્યો નીચે મુજબ છે:

1. **સુરક્ષિત અને પ્રમાણિત કેમ્પસ માર્કેટપ્લેસ પૂરું પાડવું:**
   6-અંકના ક્રિપ્ટોગ્રાફિક Email OTP વેરિફિકેશન, પાસવર્ડ હેશિંગ અને CSRF સુરક્ષા સાથે માત્ર કૉલેજના વિદ્યાર્થીઓ માટે સુરક્ષિત ઓનલાઇન પ્લેટફોર્મ ઉપલબ્ધ કરાવવું.

2. **શૈક્ષણિક વસ્તુઓની સરળ લે-વેચ (Buy & Sell) શક્ય બનાવવી:**
   વિદ્યાર્થીઓને પોતાનાં પુસ્તકો, કેલ્ક્યુલેટર, ડ્રોઇંગ ટૂલ્સ અને ઇલેક્ટ્રોનિક્સ વધુમાં વધુ 5 ફોટા સાથે સરળતાથી લિસ્ટ કરવા અને જુનિયર વિદ્યાર્થીઓને વાજબી કિંમતે ખરીદવા સક્ષમ બનાવવું.

3. **મેન્યુઅલ સમય અને મહેનતની બચત કરવી:**
   શક્તિશાળી સર્ચ, કેટેગરી ફિલ્ટર, પ્રાઇસ સોર્ટિંગ અને ઓટોમેટિક `available` / `sold` સ્ટેટસ મેનેજમેન્ટ દ્વારા મેન્યુઅલ પૂછપરછનો સમય ઘટાડવો.

4. **પારદર્શક ઓર્ડર, પેમેન્ટ અને રસીદ વ્યવસ્થા સ્થાપિત કરવી:**
   દરેક ખરીદી માટે યુનિક Order ID અને Transaction ID જનરેટ કરવા, ઓર્ડર સ્ટેટસ (`Confirmed` -> `In Progress` -> `Delivered` / `Cancelled`) ટ્રેક કરવા અને A4 પ્રિન્ટેબલ ડિજિટલ રસીદ આપવી.

5. **સુરક્ષિત કેમ્પસ હેન્ડઓવર અને સીધો સંવાદ:**
   નિર્ધારિત **Approved Campus Meetup Points** (જેમ કે Central Library Lawn, College Canteen Entrance વગેરે) અને પ્રોડક્ટ-લિંક્ડ લાઇવ ચેટ દ્વારા સલામત આપ-લે સુનિશ્ચિત કરવી.

6. **વિશ્વસનીય મોડરેશન અને ડેટા-આધારિત સંચાલન:**
   ખોટા કે શંકાસ્પદ લિસ્ટિંગને રિપોર્ટ કરવાની સુવિધા, વેરિફાઇડ બાયર રિવ્યુ, અને એડમિન માટે રીઅલ-ટાઇમ ડેશબોર્ડ ચાર્ટ્સ તથા CSV રિપોર્ટ એક્સપોર્ટ પૂરા પાડવા.

---

<div style="page-break-after: always;"></div>

### 7.2 પ્રોજેક્ટનો અવકાશ (Scope)

**1. સિસ્ટમના કાર્યક્ષેત્રમાં આવતી બાબતો (In-Scope):**
- **યુઝર રોલ્સ:** આ સિસ્ટમ મુખ્યત્વે બે ભૂમિકાઓ — **Student** (જે એક સાથે ખરીદદાર અને વેચનાર બંને બની શકે છે) અને **Admin** (કેમ્પસ માર્કેટપ્લેસ સંચાલક) માટે બનાવવામાં આવી છે.
- **કેમ્પસ-કેન્દ્રિત કામગીરી:** આ પ્લેટફોર્મ એક નિશ્ચિત કૉલેજ કેમ્પસ પૂરતું સીમિત છે, જ્યાં વસ્તુઓની ડિલિવરી કૂરિયર દ્વારા નહીં પરંતુ એડમિન દ્વારા મંજૂર કરાયેલા **Campus Meetup Locations** પર રૂબરૂ કરવામાં આવે છે.
- **સંપૂર્ણ ઈ-કોમર્સ અને કોમ્યુનિકેશન વર્કફ્લો:** OTP રજીસ્ટ્રેશન, લોગિન, પાસવર્ડ રીસેટ, પ્રોડક્ટ CRUD (મલ્ટિ-ઇમેજ અપલોડ સાથે), વિશલિસ્ટ, શોપિંગ કાર્ટ, ચેકઆઉટ, સિમ્યુલેટેડ ડેમો પેમેન્ટ (Success અને Failure બંને ફ્લો સાથે), ઓર્ડર ટ્રેકિંગ, સેલર ઓર્ડર મેનેજમેન્ટ, લાઇવ પોલિંગ ચેટ, વેરિફાઇડ રિવ્યુ અને રિપોર્ટિંગ સિસ્ટમનો સમાવેશ થાય છે.
- **એડમિન કંટ્રોલ અને CMS:** એડમિન યુઝર એક્ટિવેશન/રોલ, સત્તાવાર (Official) અને ફીચર્ડ પ્રોડક્ટ્સ, કેટેગરી (આઇકોન/ઇમેજ સાથે), હોમપેજ બેનર્સ, ઓફર્સ અને જાહેરાતો (Announcements), મીટઅપ લોકેશન, પેમેન્ટ લોગ્સ, રિપોર્ટ્સ અને ઓર્ડર CSV એક્સપોર્ટનું સંચાલન કરી શકે છે.

**2. સિસ્ટમની મર્યાદાઓ (Current Boundaries):**
- **પેમેન્ટ મોડ:** હાલના તબક્કામાં પેમેન્ટ સિસ્ટમ **Simulated Demo Payment** મોડ પર કાર્ય કરે છે (UPI, Card, Net Banking, Wallet ના ડેમો વિકલ્પો સાથે), જેમાં વાસ્તવિક બેંક ખાતામાંથી નાણાં કપાતા નથી.
- **સિંગલ-યુનિટ કેમ્પસ વસ્તુઓ:** દરેક સેકન્ડ-હેન્ડ પ્રોડક્ટ સામાન્ય રીતે એક વિદ્યાર્થી પાસે ઉપલબ્ધ યુનિક આઇટમ હોવાથી ખરીદી પૂર્ણ થતાં જ પ્રોડક્ટ `sold` તરીકે ચિહ્નિત થાય છે.

**3. ભવિષ્યનો અવકાશ (Future Scope):**
- Razorpay અથવા Stripe જેવા વાસ્તવિક પેમેન્ટ ગેટવેનું ઇન્ટિગ્રેશન.
- કૉલેજ ERP અથવા યુનિવર્સિટી SSO સાથે સીધું લિંકિંગ અને મલ્ટિ-કોલેજ નેટવર્ક સપોર્ટ.
- પુશ નોટિફિકેશન અને ડેડિકેટેડ Android/iOS મોબાઇલ એપ.

---

<div style="page-break-after: always;"></div>

### 7.3 System Features

#### A. New System (ગુજરાતી): Stakeholders/Users, Basic Modules, Functionality & Algorithms

##### 1. સિસ્ટમના મુખ્ય હિસ્સેદારો / વપરાશકર્તાઓ (Stakeholders / Users)

**CollegeMarket** સિસ્ટમમાં વપરાશકર્તાઓને તેમની ભૂમિકા અને અધિકારો (Role-Based Access Control) મુજબ ત્રણ સ્તરમાં વહેંચવામાં આવ્યા છે:

| ક્રમ | હિસ્સેદાર (Stakeholder) | ભૂમિકા અને અધિકારો (Role & Responsibilities) |
|---|---|---|
| **1** | **મુલાકાતી (Guest / Unregistered User)** | હોમપેજ, એક્ટિવ બેનર્સ, કેમ્પસ જાહેરાતો, ઓફર્સ, કેટેગરી અને ઉપલબ્ધ પ્રોડક્ટ્સ જોઈ શકે છે; સર્ચ અને ફિલ્ટર કરી શકે છે; તથા Email OTP દ્વારા Student એકાઉન્ટ રજીસ્ટર કરી શકે છે. |
| **2** | **વિદ્યાર્થી (Registered Student – Buyer & Seller)** | એક જ Student એકાઉન્ટ દ્વારા વસ્તુ **ખરીદી (Buy)** અને **વેચી (Sell)** બંને શકે છે. પ્રોડક્ટ લિસ્ટિંગ (મહત્તમ 5 ફોટા), વિશલિસ્ટ, કાર્ટ, ચેકઆઉટ/ડેમો પેમેન્ટ, ઓર્ડર ટ્રેકિંગ અને કેન્સલેશન, સેલર ઓર્ડર સ્ટેટસ અપડેટ, લાઇવ ચેટ, વેરિફાઇડ રિવ્યુ, પ્રોડક્ટ રિપોર્ટિંગ અને શૈક્ષણિક પ્રોફાઇલ મેનેજમેન્ટનો ઉપયોગ કરી શકે છે. |
| **3** | **કેમ્પસ એડમિનિસ્ટ્રેટર (Campus Admin)** | સમગ્ર સિસ્ટમનું સંચાલન અને નિરીક્ષણ કરે છે. યુઝર્સને Active/Deactive કરવા, રોલ બદલવા, Official/Featured પ્રોડક્ટ્સ ઉમેરવા/મેનેજ કરવા, કેટેગરી (આઇકોન/ઇમેજ), ઓફર્સ-જાહેરાતો, હોમપેજ બેનર્સ, માન્ય મીટઅપ લોકેશન, ઓર્ડર્સ, પેમેન્ટ ઓડિટ લોગ્સ, રિવ્યુ મોડરેશન, શંકાસ્પદ પ્રોડક્ટ રિપોર્ટ્સનું નિરાકરણ અને CSV રિપોર્ટ એક્સપોર્ટ કરી શકે છે. |

---

##### 2. મુખ્ય મોડ્યુલ્સ / સબસિસ્ટમ્સ અને તેની કાર્યક્ષમતા (Basic Modules / Subsystems & Functionality)

આ સિસ્ટમ કુલ **9 મુખ્ય મોડ્યુલ્સ (Subsystems)** માં વિભાજિત છે:

###### મોડ્યુલ 1: ઓથેન્ટિકેશન, Email OTP વેરિફિકેશન અને પાસવર્ડ રીસેટ મોડ્યુલ
- **સંબંધિત રૂટ્સ:** `/register`, `/verify-otp`, `/resend-otp`, `/login`, `/logout`, `/forgot-password`, `/reset-password`, `/resend-reset-otp`
- **કાર્યક્ષમતા:**
  1. **રજીસ્ટ્રેશન અને રોલ સુરક્ષા:** નવું રજીસ્ટ્રેશન હંમેશા `'Student'` રોલ તરીકે જ થાય છે (કોઈ પણ બહારથી `'Admin'` રોલ મોકલે તો સિસ્ટમ તેને અવગણે છે). પાસવર્ડ ઓછામાં ઓછા 6 અક્ષરોનો હોવો જરૂરી છે અને `werkzeug.security` વડે હેશ કરીને સાચવવામાં આવે છે.
  2. **6-અંકનું Email OTP વેરિફિકેશન:** `secrets.SystemRandom()` દ્વારા 6-અંકનો ક્રિપ્ટોગ્રાફિક OTP જનરેટ થાય છે, જેની સમયમર્યાદા **5 મિનિટ**, રિસેન્ડ કૂલડાઉન **30 સેકન્ડ**, અને મહત્તમ ખોટા પ્રયાસોની મર્યાદા **5 Attempts** રાખવામાં આવી છે.
  3. **SMTP ફેઇલ્યોર રોલબેક:** જો ઈમેલ મોકલતી વખતે SMTP એરર આવે, તો પેન્ડિંગ OTP રેકોર્ડ ડેટાબેઝમાંથી રોલબેક થઈ જાય છે જેથી અધૂરું રજીસ્ટ્રેશન ન રહે.
  4. **સીધું લોગિન અને સત્ર ચકાસણી:** વેરિફાઇડ યુઝર પોતાના **ઈમેલ અથવા મોબાઇલ નંબર** વડે લોગિન કરી શકે છે. જો એડમિન કોઈ યુઝરને Deactivate (`is_active = 0`) કરે, તો તેની ચાલુ સેશન તરત જ લોગઆઉટ થઈ જાય છે.
  5. **પાસવર્ડ રીસેટ (Anti-Enumeration):** `/forgot-password` પર ઈમેલ અસ્તિત્વમાં છે કે નહીં તે જાહેર કર્યા વગર સામાન્ય સંદેશ બતાવાય છે અને OTP ચકાસણી બાદ નવો પાસવર્ડ સેટ થાય છે.

###### મોડ્યુલ 2: સ્ટોરફ્રન્ટ અને પ્રોડક્ટ ડિસ્કવરી (Buy Branch) મોડ્યુલ
- **સંબંધિત રૂટ્સ:** `/`, `/products`, `/product/<pid>`
- **કાર્યક્ષમતા:**
  1. **ડાયનેમિક હોમપેજ (`/`):** એક્ટિવ હોમપેજ બેનર્સ (તારીખ અને ક્રમ મુજબ), કેમ્પસ જાહેરાતો, પ્રમોશનલ ઓફર્સ, Official & Featured પ્રોડક્ટ્સ, Student P2P પ્રોડક્ટ્સ, એક્ટિવ કેટેગરી અને લાઇવ પ્લેટફોર્મ આંકડા દર્શાવે છે.
  2. **મલ્ટિ-ક્રાઇટેરિયા સર્ચ અને ફિલ્ટર (`/products`):** વિદ્યાર્થીઓ કીવર્ડ (`search`), કેટેગરી (`category`), સ્થિતિ (`New`, `Like New`, `Good`, `Fair`), સેલર પ્રકાર (`official` કે `student`), લઘુત્તમ-મહત્તમ કિંમત (`min_price`, `max_price`), અને સોર્ટિંગ (`newest`, `price_asc`, `price_desc`) મુજબ વસ્તુઓ શોધી શકે છે. એક પેજ પર **9 પ્રોડક્ટ્સ** પેજિનેશન સાથે દેખાય છે.
  3. **પ્રોડક્ટ વિગત પેજ (`/product/<pid>`):** મલ્ટિ-ઇમેજ ગેલેરી, સેલરની માહિતી, સરેરાશ રેટિંગ અને રિવ્યુ, વિશલિસ્ટ/કાર્ટ બટન, સેલર સાથે ચેટ લિંક, અને સંબંધિત પ્રોડક્ટ્સ દર્શાવે છે.

###### મોડ્યુલ 3: સેલર લિસ્ટિંગ અને ઇન્વેન્ટરી મેનેજમેન્ટ (Sell Branch) મોડ્યુલ
- **સંબંધિત રૂટ્સ:** `/add_product`, `/product/edit/<pid>`, `/product/toggle_status/<pid>`, `/product/delete/<pid>`
- **કાર્યક્ષમતા:**
  1. **પ્રોડક્ટ ઉમેરવું અને ચકાસણી:** વેચનાર પ્રોડક્ટનું નામ (ઓછામાં ઓછું 3 અક્ષરો), એક્ટિવ કેટેગરી, કિંમત (`> 0`), સ્થિતિ અને વર્ણન દાખલ કરે છે. વધુમાં વધુ **5 ફોટા** (`png`, `jpg`, `jpeg`, `gif`, `webp`, દરેક મહત્તમ **5 MB**) અપલોડ કરી શકાય છે, જે `product_images` ટેબલમાં સચવાય છે.
  2. **એડિટ અને અનાવશ્યક ફાઇલ સફાઈ:** વેચનાર પોતાની વસ્તુની વિગતો અપડેટ કરી શકે છે, પ્રાઇમરી ફોટો બદલી શકે છે અથવા ફોટો ડિલીટ કરી શકે છે.
  3. **સુરક્ષિત Relist નિયંત્રણ:** જો કોઈ પ્રોડક્ટ અગાઉ કોઈ એક્ટિવ ઓર્ડર દ્વારા વેચાઈ ગઈ હોય (`Confirmed`, `In Progress`, `Delivered`), તો આકસ્મિક રીતે ફરી `available` ન થઈ જાય તે માટે સ્પષ્ટ કન્ફર્મેશન ચેકબોક્સની સુરક્ષા રાખવામાં આવી છે.
  4. **પ્રોડક્ટ ડિલીટ:** એક્ટિવ ઓર્ડર ન હોય તો જ પ્રોડક્ટ અને તેના તમામ અપલોડ કરેલા ફોટા ડિસ્કમાંથી સુરક્ષિત રીતે દૂર થાય છે.

###### મોડ્યુલ 4: શોપિંગ કાર્ટ અને વિશલિસ્ટ મોડ્યુલ
- **સંબંધિત રૂટ્સ:** `/cart`, `/cart/add/<pid>`, `/cart/update/<item_id>`, `/cart/remove/<item_id>`, `/cart/clear`, `/wishlist`, `/wishlist/add/<pid>`, `/wishlist/remove/<wid>`, `/wishlist/move_to_cart/<wid>`
- **કાર્યક્ષમતા:**
  1. **સ્વયંસંચાલિત કાર્ટ:** દરેક યુઝર માટે અલગ `cart` અને `cart_items` ટેબલ જાળવવામાં આવે છે.
  2. **બિઝનેસ ગાર્ડ્સ (Guards):** કોઈ વિદ્યાર્થી પોતાની જ વેચેલી વસ્તુ કાર્ટમાં ઉમેરી શકતો નથી, તેમજ `sold` થઈ ગયેલી વસ્તુ કાર્ટ કે વિશલિસ્ટમાંથી કાર્ટમાં જઈ શકતી નથી.
  3. **વિશલિસ્ટ મેનેજમેન્ટ:** વિદ્યાર્થી પસંદગીની વસ્તુઓને `wishlist` માં સાચવી શકે છે અને એક ક્લિકથી `Move to Cart` કરી શકે છે.

###### મોડ્યુલ 5: ચેકઆઉટ, સિમ્યુલેટેડ ડેમો પેમેન્ટ અને ઓર્ડર મેનેજમેન્ટ મોડ્યુલ
- **સંબંધિત રૂટ્સ:** `/checkout`, `/payment/success/<tx_id>`, `/payment/failed/<tx_id>`, `/orders`, `/order/<order_id>`, `/order/<order_id>/cancel`, `/seller/orders`, `/seller/order/<order_id>/update_status`
- **કાર્યક્ષમતા:**
  1. **કેમ્પસ મીટઅપ પસંદગી:** ખરીદદારે એડમિન દ્વારા માન્ય `meetup_locations` માંથી પસંદગીનું સ્થળ (દા.ત., Central Library Lawn, College Canteen Entrance) અને ડિલિવરી નોટ (મહત્તમ 500 અક્ષરો) દાખલ કરવાની રહે છે.
  2. **4 ડેમો પેમેન્ટ પદ્ધતિઓ:** UPI (GPay, PhonePe, Paytm વગેરે), Credit/Debit Card (Luhn/ફોર્મેટ ચકાસણી સાથે, ડેટાબેઝમાં કાર્ડ નંબર સેવ કર્યા વગર), Net Banking (6 ડેમો બેંકો) અને Wallet (5 ડેમો વોલેટ્સ).
  3. **Success અને Failure સિમ્યુલેશન:** યુઝર ડેમો ટેસ્ટિંગ માટે `Simulate Success` અથવા `Simulate Failure` પસંદ કરી શકે છે. નિષ્ફળ પેમેન્ટમાં ઓર્ડર બનતો નથી અને કાર્ટ ખાલી થતો નથી, પરંતુ `payments` ટેબલમાં `Failed` લોગ અને `failure_reason` નોંધાય છે.
  4. **ડુપ્લિકેટ સબમિટ અને કોન્કરન્સી સુરક્ષા:** `checkout_nonce` અને SQLite `BEGIN IMMEDIATE` લોક દ્વારા એક જ વસ્તુ બે વિદ્યાર્થીઓ દ્વારા એકસાથે ખરીદાઈ જતી અટકાવાય છે.
  5. **ઓર્ડર ટ્રેકિંગ અને કેન્સલેશન:** ખરીદદાર `Confirmed` કે `In Progress` ઓર્ડર કેન્સલ કરી શકે છે (જેનાથી પ્રોડક્ટ ફરી `available` થઈ જાય છે અને પેમેન્ટ સ્ટેટસ `Refunded` થાય છે). વેચનાર `/seller/orders` પરથી ઓર્ડરનું સ્ટેટસ `Confirmed` -> `In Progress` -> `Delivered` અપડેટ કરી શકે છે.

###### મોડ્યુલ 6: બાયર-સેલર ડાયરેક્ટ મેસેજિંગ (Live Chat) મોડ્યુલ
- **સંબંધિત રૂટ્સ:** `/messages`, `/messages/poll`
- **કાર્યક્ષમતા:**
  1. **પ્રોડક્ટ-કોન્ટેક્સ્ટ ચેટ:** ખરીદદાર કોઈ પ્રોડક્ટ પેજ પરથી સીધું "Chat with Seller" પર ક્લિક કરે ત્યારે મેસેજ સાથે `product_id` સંદર્ભ તરીકે જોડાય છે.
  2. **રીઅલ-ટાઇમ પોલિંગ અને Unread Count:** `/messages/poll` JSON API દ્વારા દર થોડી સેકન્ડે નવા મેસેજ અપડેટ થાય છે, અનરીડ મેસેજ આપમેળે `read` માર્ક થાય છે અને નેવબારનો અનરીડ બેજ લાઇવ અપડેટ થાય છે.

###### મોડ્યુલ 7: વેરિફાઇડ બાયર રિવ્યુ અને પ્રોડક્ટ રિપોર્ટિંગ મોડ્યુલ
- **સંબંધિત રૂટ્સ:** `/review/add/<pid>`, `/product/<pid>/report`
- **કાર્યક્ષમતા:**
  1. **વેરિફાઇડ રિવ્યુ નિયમ:** માત્ર તે જ વિદ્યાર્થી 1 થી 5 સ્ટાર રેટિંગ અને કોમેન્ટ આપી શકે છે જેણે તે પ્રોડક્ટ વાસ્તવમાં ઓર્ડર કરીને ખરીદી હોય (`Confirmed`, `In Progress` અથવા `Delivered` ઓર્ડર). એક યુઝર એક પ્રોડક્ટ પર એક જ રિવ્યુ આપી શકે છે.
  2. **શંકાસ્પદ લિસ્ટિંગ રિપોર્ટિંગ:** લોગિન થયેલ વિદ્યાર્થી ખોટી, નકલી, સ્પામ કે પ્રતિબંધિત વસ્તુ સામે 6 નિર્ધારિત કારણોમાંથી એક પસંદ કરીને રિપોર્ટ નોંધાવી શકે છે (`product_reports` ટેબલ).

###### મોડ્યુલ 8: વિદ્યાર્થી ડેશબોર્ડ અને શૈક્ષણિક પ્રોફાઇલ મોડ્યુલ
- **સંબંધિત રૂટ્સ:** `/dashboard`, `/profile`
- **કાર્યક્ષમતા:**
  1. **પર્સનલ ડેશબોર્ડ:** વિદ્યાર્થીના પોતાના લિસ્ટ કરેલા પ્રોડક્ટ્સ, કુલ ખરીદી, કુલ વેચાણ અને વેચાણ ઓર્ડર્સની સંખ્યા દર્શાવે છે.
  2. **શૈક્ષણિક માહિતી અને OTP પાસવર્ડ ચેન્જ:** વિદ્યાર્થી પોતાનું નામ, ફોન, પ્રોફાઇલ ફોટો તેમજ **Department, Semester, Academic Year, Hostel / Block** અપડેટ કરી શકે છે. પ્રોફાઇલમાંથી પાસવર્ડ બદલવા માટે પણ વર્તમાન પાસવર્ડ + Email OTP વેરિફિકેશન ફરજિયાત છે.

###### મોડ્યુલ 9: કેમ્પસ એડમિન કંટ્રોલ સેન્ટર, મોડરેશન અને CMS મોડ્યુલ
- **સંબંધિત રૂટ્સ:** `/admin`, `/admin/users`, `/admin/products`, `/admin/categories`, `/admin/orders`, `/admin/payments`, `/admin/reviews`, `/admin/reports`, `/admin/offers-announcements`, `/admin/banners`, `/admin/meetup-locations`, `/admin/export/orders-csv`
- **કાર્યક્ષમતા:**
  1. **ડેશબોર્ડ એનાલિટિક્સ:** કુલ વિદ્યાર્થીઓ, પ્રોડક્ટ્સ, ઓર્ડર્સ, પેમેન્ટ્સ, નેટ રેવન્યુ અને પેન્ડિંગ રિપોર્ટ્સના KPI કાર્ડ્સ ઉપરાંત **Chart.js** દ્વારા 3 ગ્રાફ (Category Bar Chart, Active vs Cancelled Orders Doughnut, Payment Success vs Failure Doughnut).
  2. **યુઝર અને પ્રોડક્ટ નિયંત્રણ:** યુઝર Active/Deactivate કરવા, Role (`Student`/`Admin`) બદલવો, Official Store પ્રોડક્ટ્સ અને Featured પ્રોડક્ટ્સ મેનેજ કરવા.
  3. **CMS (Content Management):** કેટેગરી (આઇકોન/ઇમેજ), હોમપેજ બેનર્સ (Display Order અને Start/End તારીખ સાથે), કેમ્પસ જાહેરાતો, પ્રમોશનલ ઓફર્સ અને માન્ય મીટઅપ લોકેશનનું સંપૂર્ણ CRUD સંચાલન.
  4. **મોડરેશન અને ઓડિટ:** રિવ્યુ ડિલીટ કરવા, રિપોર્ટ્સ (`Pending` -> `Reviewed` -> `Resolved`) પર કાર્યવાહી કરવી, પેમેન્ટ લોગ્સ જોવા અને તમામ ઓર્ડર્સનો **CSV રિપોર્ટ** ડાઉનલોડ કરવો.

---

##### 3. સિસ્ટમમાં વપરાયેલ મુખ્ય એલ્ગોરિધમ્સ (Key Algorithms)

**એલ્ગોરિધમ 1: ક્રિપ્ટોગ્રાફિક Email OTP વેરિફિકેશન અને બ્રુટ-ફોર્સ સુરક્ષા**
```text
Step 1: Start
Step 2: User submits Registration Form (name, email, password, confirm_password, phone).
Step 3: Validate non-empty fields, email regex, password == confirm_password, and len(password) >= 6.
Step 4: Check if verified user already exists for email; if yes, redirect to Login.
Step 5: Generate 6-digit OTP using secrets.SystemRandom().randint(100000, 999999).
Step 6: Hash OTP and password with Werkzeug generate_password_hash().
Step 7: Set expires_at = now + 5 minutes, resend_available_at = now + 30 seconds, attempts = 0.
Step 8: Store temporary record in `email_otp` table and dispatch HTML email via SMTP.
        If SMTP fails -> DELETE pending record from `email_otp` (Rollback) and show error.
Step 9: On OTP submission:
        a) If current_time > expires_at -> Reject as expired.
        b) If check_password_hash(otp_hash, entered_otp) is False:
           Increment attempts = attempts + 1.
           If attempts >= 5 -> Delete `email_otp` record & invalidate session (Brute-force lock).
        c) If OTP matches -> INSERT user into `users` (is_verified=1, role='Student'),
           create empty `cart`, delete `email_otp` row, and log user in.
Step 10: End
```

**એલ્ગોરિધમ 2: એટોમિક ટ્રાન્ઝેક્શનલ ચેકઆઉટ અને કોન્કરન્સી નિયંત્રણ (Atomic Checkout)**
```text
Step 1: Start (User submits Checkout form with meetup_point, delivery_note, payment method, checkout_nonce).
Step 2: Verify `checkout_nonce == session['checkout_nonce']`; if mismatch, block duplicate submission.
Step 3: Validate `meetup_point` against active records in `meetup_locations` and validate payment details.
Step 4: Generate unique Transaction ID: "TXN-CM-" + timestamp + random hex.
Step 5: If `simulate_outcome == 'failed'`:
        Insert `Failed` record in `payments` (order_id=NULL), keep cart intact, redirect to `/payment/failed/<tx_id>`.
Step 6: For successful checkout, acquire SQLite immediate write lock (`BEGIN IMMEDIATE`):
        a) Fetch `cart_items` joined with `products`.
        b) Verify all items have `status == 'available'` and `seller_id != buyer_id`. If any fail -> ROLLBACK.
        c) Compute `total_amount = SUM(price * quantity)`.
        d) INSERT into `orders` (status='Confirmed').
        e) For each item:
           Execute `UPDATE products SET status = 'sold' WHERE product_id = ? AND status = 'available'`.
           If affected rowcount != 1 -> Raise concurrency error & ROLLBACK.
           INSERT into `order_items` (price_at_purchase = current price).
        f) INSERT into `payments` (order_id, transaction_id, status='Completed').
        g) DELETE items from `cart_items` for buyer's cart.
        h) COMMIT transaction & clear `checkout_nonce`.
Step 7: Redirect to `/payment/success/<tx_id>` (Digital Receipt).
Step 8: End
```

**એલ્ગોરિધમ 3: મલ્ટિ-ક્રાઇટેરિયા પ્રોડક્ટ સર્ચ, ફિલ્ટર અને પેજિનેશન**
```text
Step 1: Read query parameters: search, category, condition, seller_type, min_price, max_price, sort, page.
Step 2: Initialize parameterized SQL base query: WHERE p.status = 'available'.
Step 3: Dynamically append parameterized conditions (no string interpolation of user input):
        - If search -> AND (product_name LIKE ? OR description LIKE ?)
        - If category is digit -> AND category_id = ?
        - If condition -> AND condition = ?
        - If seller_type == 'official' -> AND (is_official = 1 OR role = 'Admin')
        - If seller_type == 'student' -> AND is_official = 0 AND role = 'Student'
        - If min_price / max_price numeric -> AND price >= ? / price <= ?
Step 4: Count matching rows (`total_count`), compute `total_pages = ceil(total_count / 9)` and `offset = (page - 1) * 9`.
Step 5: Apply sorting (`price ASC`, `price DESC`, or `is_featured DESC, created_at DESC`) with `LIMIT 9 OFFSET ?`.
Step 6: Return paginated product list with rating & review count subqueries.
```

**એલ્ગોરિધમ 4: ઇમેજ અપલોડ સુરક્ષા અને CSV ફોર્મ્યુલા ઇન્જેક્શન રક્ષણ**
- **Image Validation:** ફાઇલનું એક્સટેન્શન (`png`, `jpg`, `jpeg`, `gif`, `webp`), કદ (`<= 5 MB`), અને `PIL.Image.verify()` દ્વારા વાસ્તવિક ઇમેજ હોવાની ખાતરી કરવામાં આવે છે; ત્યારબાદ UUID સાથે યુનિક નામ આપીને સેવ કરવામાં આવે છે. પ્રોડક્ટ ડિલીટ થાય ત્યારે વણવપરાયેલી ઇમેજ ફાઇલો ડિસ્ક પરથી દૂર કરાય છે.
- **CSV Sanitization (`_csv_safe`):** CSV એક્સપોર્ટ કરતી વખતે જો કોઈ સેલ `=`, `+`, `-`, `@`, `\t`, અથવા `\r` થી શરૂ થાય, તો તેની આગળ સિંગલ ક્વોટ (`'`) ઉમેરીને Excel/CSV ફોર્મ્યુલા ઇન્જેક્શન અટકાવવામાં આવે છે.

---

#### B. Development Environment (Hardware & Software Environment)

##### 1. Hardware Environment (હાર્ડવેર જરૂરિયાતો)

| ઘટક (Component) | લઘુત્તમ (Minimum) | ભલામણ કરેલ (Recommended – Development/Server) |
|---|---|---|
| **Processor (CPU)** | Dual-Core 2.0 GHz (Intel Core i3 / AMD Ryzen 3) | Quad-Core 2.4 GHz+ (Intel Core i5/i7 / Ryzen 5+) |
| **RAM** | 4 GB | 8 GB અથવા વધુ |
| **Storage (Hard Disk / SSD)** | 2 GB ફ્રી સ્પેસ | 10 GB+ SSD (અપલોડેડ ઇમેજ અને ડેટાબેઝ માટે) |
| **Display** | 1366 × 768 રિઝોલ્યુશન | 1920 × 1080 (Full HD) |
| **Network** | સ્થાનિક બ્રાઉઝર ટેસ્ટિંગ માટે લોકલહોસ્ટ; OTP ઈમેલ માટે ઇન્ટરનેટ | બ્રોડબેન્ડ ઇન્ટરનેટ કનેક્શન (SMTP ઈમેલ ડિલિવરી માટે) |

##### 2. Software Environment (સોફ્ટવેર સ્ટેક)

| સ્તર (Layer) | ટેક્નોલોજી / ટૂલ (Technology / Tool) | વર્ઝન / વિગત (Version / Details from Project) |
|---|---|---|
| **Operating System** | Microsoft Windows 10 / 11 (Cross-platform Linux/macOS compatible) | Windows (Workspace Environment) |
| **Programming Language** | Python | Python 3.12 |
| **Web Framework** | Flask | `Flask >= 2.3.0` |
| **Security & CSRF** | Flask-WTF & Werkzeug Security | `Flask-WTF >= 1.2.0` (`CSRFProtect`), `Werkzeug >= 2.3.0` (`generate_password_hash`, `check_password_hash`) |
| **Database Engine** | SQLite 3 (Relational DB) | `sqlite3` (`PRAGMA foreign_keys = ON`, `marketplace.db`, `schema.sql`) |
| **Image Processing** | Pillow (PIL) | `Pillow >= 10.0.0` |
| **Configuration Management** | python-dotenv | `python-dotenv >= 1.0.0` (`.env` SMTP અને Secret Key સેટિંગ્સ) |
| **Email Service** | Python `smtplib` + SSL/TLS | Gmail SMTP (`smtp.gmail.com:587`) / Mock OTP Delivery Mode |
| **Frontend Markup & Styling** | HTML5, CSS3, Bootstrap 5, FontAwesome 6, Poppins | Local vendor bundle (`static/vendor/` + `static/css/style.css` Aurora Flow) |
| **Data Visualization** | Chart.js | `chart.umd.min.js` (Admin Analytics Bar & Doughnut Charts) |
| **Testing Framework** | Python `unittest` | `test_marketplace.py`, `test_otp_verification.py`, `test_features_and_security.py` |
| **IDE / Editor** | Visual Studio Code | `.vscode/` workspace config |

---

<div style="page-break-after: always;"></div>

#### C. DFD / UML Diagrams (Actual)

##### 1. Context Level DFD (Level 0 DFD)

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

---

##### 2. Level 1 DFD (Detailed Data Flow Diagram)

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

---

##### 3. Use Case Diagram (Actual System Actors & Use Cases)

```mermaid
flowchart LR
    subgraph Actors_Left["Primary Actors"]
        Guest["Guest Visitor"]
        Student["Registered Student (Buyer & Seller)"]
    end

    subgraph System_Boundary["CollegeMarket System Boundary"]
        UC1(["Browse & Search Products"])
        UC2(["Register & Verify Email OTP"])
        UC3(["Login & Reset Password via OTP"])
        UC4(["Post / Edit / Delete Listing (Sell)"])
        UC5(["Manage Cart & Wishlist"])
        UC6(["Checkout & Demo Payment"])
        UC7(["View Receipt & Cancel Order"])
        UC8(["Manage Seller Incoming Orders"])
        UC9(["Live Chat with Buyer / Seller"])
        UC10(["Submit Verified Review & Report"])
        UC11(["Manage Profile & Academic Info"])
        UC12(["Manage Users & Roles"])
        UC13(["Manage Official Products & Categories"])
        UC14(["Manage Banners, Offers, Announcements, Meetup Points"])
        UC15(["Moderate Reviews & Resolve Reports"])
        UC16(["View Analytics Dashboard & Export CSV"])
    end

    subgraph Actors_Right["Administration"]
        Admin["Campus Administrator"]
    end

    Guest --> UC1
    Guest --> UC2

    Student --> UC1
    Student --> UC3
    Student --> UC4
    Student --> UC5
    Student --> UC6
    Student --> UC7
    Student --> UC8
    Student --> UC9
    Student --> UC10
    Student --> UC11

    Admin --> UC3
    Admin --> UC12
    Admin --> UC13
    Admin --> UC14
    Admin --> UC15
    Admin --> UC16
```

---

##### 4. Class Diagram (Actual Domain Model)

```mermaid
classDiagram
    class User {
        +int user_id
        +str name
        +str email
        +str password
        +str phone
        +str profile
        +str role
        +int is_active
        +int is_verified
        +str department
        +str semester
        +str academic_year
        +str hostel_block
        +datetime created_at
        +register()
        +login()
        +update_profile()
    }

    class Category {
        +int category_id
        +str category_name
        +str description
        +str icon
        +str image
        +int is_active
    }

    class Product {
        +int product_id
        +str product_name
        +str description
        +decimal price
        +str condition
        +str image
        +int seller_id
        +int category_id
        +str status
        +int is_official
        +int is_featured
        +int stock_quantity
        +datetime created_at
        +create_listing()
        +toggle_status()
    }

    class ProductImage {
        +int image_id
        +int product_id
        +str filename
        +int is_primary
        +datetime created_at
    }

    class Cart {
        +int cart_id
        +int user_id
        +datetime created_at
        +get_or_create()
    }

    class CartItem {
        +int cart_item_id
        +int cart_id
        +int product_id
        +int quantity
        +datetime added_at
    }

    class Order {
        +int order_id
        +int buyer_id
        +decimal total_amount
        +str meetup_point
        +str delivery_note
        +datetime order_date
        +str status
        +place_order()
        +cancel_order()
    }

    class OrderItem {
        +int order_item_id
        +int order_id
        +int product_id
        +int quantity
        +decimal price_at_purchase
    }

    class Payment {
        +int payment_id
        +int order_id
        +int user_id
        +str transaction_id
        +decimal amount
        +str payment_method
        +str payment_mode
        +str failure_reason
        +datetime payment_date
        +str status
    }

    class Wishlist {
        +int wishlist_id
        +int user_id
        +int product_id
        +datetime added_date
        +move_to_cart()
    }

    class Review {
        +int review_id
        +int user_id
        +int product_id
        +int rating
        +str comment
        +datetime review_date
    }

    class Message {
        +int message_id
        +int sender_id
        +int receiver_id
        +int product_id
        +str message
        +datetime sent_date
        +str status
    }

    class ProductReport {
        +int report_id
        +int product_id
        +int reporter_id
        +str reason
        +str description
        +str status
        +str admin_action
        +int reviewed_by
        +datetime created_at
        +datetime reviewed_at
    }

    User "1" --> "0..*" Product : sells
    Category "1" --> "0..*" Product : categorizes
    Product "1" --> "1..*" ProductImage : has
    User "1" --> "1" Cart : owns
    Cart "1" --> "0..*" CartItem : contains
    Product "1" --> "0..*" CartItem : referenced_in
    User "1" --> "0..*" Order : places
    Order "1" --> "1..*" OrderItem : includes
    Product "1" --> "0..*" OrderItem : ordered_as
    Order "1" --> "0..1" Payment : paid_via
    User "1" --> "0..*" Wishlist : saves
    Product "1" --> "0..*" Wishlist : wishlisted_in
    User "1" --> "0..*" Review : writes
    Product "1" --> "0..*" Review : receives
    User "1" --> "0..*" Message : sends_or_receives
    User "1" --> "0..*" ProductReport : submits_or_reviews
    Product "1" --> "0..*" ProductReport : reported_in
```

---

##### 5. Activity Diagram (Actual – Registration, Buy Branch & Sell Branch)

```mermaid
flowchart TD
    Start(["Start"]) --> Auth{"Registered & Logged In?"}
    Auth -->|"No"| Reg["Enter Registration Details (/register)"]
    Reg --> SendOTP["Generate & Email 6-Digit OTP (5 min expiry)"]
    SendOTP --> VerifyOTP{"Valid OTP within 5 attempts?"}
    VerifyOTP -->|"No"| RetryOTP{"Resend / Retry?"}
    RetryOTP -->|"Yes"| VerifyOTP
    RetryOTP -->|"Max attempts exceeded"| Reg
    VerifyOTP -->|"Yes"| CreateAcc["Create Verified Student & Cart -> Login"]

    Auth -->|"Yes"| Dash["Logged-In Campus Session"]
    CreateAcc --> Dash

    Dash --> Branch{"Select Action Branch"}

    %% Sell Branch
    Branch -->|"Sell Product"| Sell1["Enter Product Details & Upload up to 5 Photos (/add_product)"]
    Sell1 --> Sell2{"Validation Passed?"}
    Sell2 -->|"No"| Sell1
    Sell2 -->|"Yes"| Sell3["Save to products (status=available) & product_images"]
    Sell3 --> Sell4["Manage Incoming Orders (/seller/orders) & Update Status"]
    Sell4 --> EndNode(["End"])

    %% Buy Branch
    Branch -->|"Buy Product"| Buy1["Search & Filter Products (/products)"]
    Buy1 --> Buy2{"Product Found & Available?"}
    Buy2 -->|"No"| Buy1
    Buy2 -->|"Yes"| Buy3["View Product Detail, Gallery & Reviews (/product/pid)"]
    Buy3 --> BuyOpt{"Action?"}
    BuyOpt -->|"Chat"| Chat["Send Product-Context Message (/messages)"]
    Chat --> Buy3
    BuyOpt -->|"Add to Cart"| Cart["View Cart (/cart) & Proceed to Checkout (/checkout)"]
    Cart --> Pay["Select Meetup Point, Payment Method & Submit"]
    Pay --> PayOut{"Simulated Outcome?"}
    PayOut -->|"Failed"| LogFail["Log Failed Payment -> Show Retry Page"]
    LogFail --> Cart
    PayOut -->|"Success"| Atomic["BEGIN IMMEDIATE: Create Order, Mark Product sold, Log Payment, Clear Cart"]
    Atomic --> Receipt["Show Payment Success & Printable A4 Receipt (/order/id)"]
    Receipt --> EndNode
```

---

##### 6. Sequence Diagram (Actual – Atomic Checkout & Payment Flow)

```mermaid
sequenceDiagram
    actor Buyer as Student Buyer
    participant UI as Checkout View (/checkout)
    participant App as Flask Controller
    participant DB as SQLite (marketplace.db)

    Buyer->>UI: Open Checkout Page
    UI->>App: GET /checkout
    App->>DB: Fetch cart_items & active meetup_locations
    App-->>UI: Render checkout.html + checkout_nonce

    Buyer->>UI: Choose Meetup Point, Payment Method & Submit
    UI->>App: POST /checkout (CSRF + checkout_nonce)
    App->>App: Validate nonce, meetup_point, payment inputs & generate TXN ID

    alt Simulate Failure
        App->>DB: INSERT INTO payments (order_id=NULL, status='Failed')
        App-->>Buyer: Redirect to /payment/failed/<tx_id>
    else Simulate Success
        App->>DB: BEGIN IMMEDIATE
        App->>DB: Verify cart items are 'available' & seller_id != buyer_id
        App->>DB: INSERT INTO orders (status='Confirmed')
        App->>DB: UPDATE products SET status='sold' WHERE status='available'
        App->>DB: INSERT INTO order_items & payments (status='Completed')
        App->>DB: DELETE FROM cart_items
        App->>DB: COMMIT
        App-->>Buyer: Redirect to /payment/success/<tx_id>
    end
```

---

<div style="page-break-after: always;"></div>

#### D. ERD – Entity Relationship Diagram (Actual)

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

*(Note: Independent utility tables `email_otp` (keyed by `email`) and `meetup_locations` (referenced at order checkout via `orders.meetup_point`) are also part of the physical schema in `schema.sql`, making 18 total tables.)*

---

<div style="page-break-after: always;"></div>

#### E. Data Dictionary / Data Design (Actual – From `schema.sql`)

નીચેની ડેટા ડિક્શનરી પ્રોજેક્ટની વાસ્તવિક `schema.sql` ફાઇલમાં રહેલા તમામ **18 SQLite ટેબલ્સ**, તેના દરેક કોલમ, ડેટા ટાઇપ, Constraints અને હેતુની સંપૂર્ણ વિગત દર્શાવે છે (`PRAGMA foreign_keys = ON`):

##### 1. `users` (Students & Administrators)
| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `user_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | યુઝરની યુનિક ID |
| `name` | `VARCHAR(100)` | `NOT NULL` | વિદ્યાર્થી અથવા એડમિનનું પૂરું નામ |
| `email` | `VARCHAR(120)` | `NOT NULL, UNIQUE` | કૉલેજ ઈમેલ એડ્રેસ |
| `password` | `VARCHAR(255)` | `NOT NULL` | Werkzeug દ્વારા હેશ કરેલ પાસવર્ડ |
| `phone` | `VARCHAR(20)` | `NULL` | મોબાઇલ / WhatsApp નંબર |
| `profile` | `VARCHAR(255)` | `DEFAULT 'default_avatar.png'` | પ્રોફાઇલ અવતાર ફાઇલનું નામ |
| `role` | `VARCHAR(20)` | `NOT NULL, DEFAULT 'Student', CHECK (role IN ('Student', 'Admin'))` | યુઝરનો રોલ (`Student` અથવા `Admin`) |
| `is_active` | `INTEGER` | `NOT NULL, DEFAULT 1` | એકાઉન્ટ સ્થિતિ (`1`=Active, `0`=Deactivated) |
| `is_verified` | `INTEGER` | `NOT NULL, DEFAULT 1` | Email OTP વેરિફિકેશન સ્થિતિ |
| `department` | `VARCHAR(100)` | `NULL` | વિદ્યાર્થીનો વિભાગ (દા.ત., CSE, IT) |
| `semester` | `VARCHAR(30)` | `NULL` | વર્તમાન સેમેસ્ટર |
| `academic_year` | `VARCHAR(30)` | `NULL` | શૈક્ષણિક વર્ષ |
| `hostel_block` | `VARCHAR(100)` | `NULL` | હોસ્ટેલ અથવા કેમ્પસ બ્લોક |
| `created_at` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | એકાઉન્ટ બનાવ્યાની તારીખ-સમય |

##### 2. `categories` (Product Categories)
| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `category_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | કેટેગરીની યુનિક ID |
| `category_name` | `VARCHAR(100)` | `NOT NULL, UNIQUE` | કેટેગરીનું નામ |
| `description` | `TEXT` | `NULL` | કેટેગરીનું વર્ણન |
| `icon` | `VARCHAR(80)` | `DEFAULT 'fas fa-tag'` | FontAwesome આઇકોન ક્લાસ |
| `image` | `VARCHAR(255)` | `NULL` | વૈકલ્પિક કેટેગરી થમ્બનેલ ઇમેજ |
| `is_active` | `INTEGER` | `NOT NULL, DEFAULT 1` | કેટેગરી સક્રિય છે કે નહીં |

##### 3. `products` (Student & Official Listings)
| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `product_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | પ્રોડક્ટની યુનિક ID |
| `product_name` | `VARCHAR(150)` | `NOT NULL` | પ્રોડક્ટનું શીર્ષક |
| `description` | `TEXT` | `NULL` | પ્રોડક્ટની વિગતવાર માહિતી |
| `price` | `DECIMAL(10, 2)` | `NOT NULL, CHECK (price >= 0)` | વેચાણ કિંમત (INR ₹) |
| `condition` | `VARCHAR(50)` | `NOT NULL, DEFAULT 'Good'` | વસ્તુની સ્થિતિ (`New`, `Like New`, `Good`, `Fair`) |
| `image` | `VARCHAR(255)` | `DEFAULT 'default_product.png'` | પ્રાઇમરી ફોટો ફાઇલ |
| `seller_id` | `INTEGER` | `NOT NULL, FK -> users(user_id) ON DELETE CASCADE` | વેચનાર યુઝર ID |
| `category_id` | `INTEGER` | `NOT NULL, FK -> categories(category_id) ON DELETE RESTRICT` | કેટેગરી ID |
| `status` | `VARCHAR(20)` | `NOT NULL, DEFAULT 'available', CHECK (status IN ('available', 'sold'))` | પ્રોડક્ટ સ્થિતિ |
| `is_official` | `INTEGER` | `NOT NULL, DEFAULT 0` | કેમ્પસ ઓફિશિયલ સ્ટોર આઇટમ ફ્લેગ |
| `is_featured` | `INTEGER` | `NOT NULL, DEFAULT 0` | હોમપેજ ફીચર્ડ ફ્લેગ |
| `stock_quantity` | `INTEGER` | `NOT NULL, DEFAULT 1, CHECK (stock_quantity >= 1)` | સ્ટોક જથ્થો |
| `created_at` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | લિસ્ટિંગની તારીખ-સમય |

##### 4. `product_images` (Multi-Photo Gallery)
| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `image_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | ઇમેજની યુનિક ID |
| `product_id` | `INTEGER` | `NOT NULL, FK -> products(product_id) ON DELETE CASCADE` | સંબંધિત પ્રોડક્ટ ID |
| `filename` | `VARCHAR(255)` | `NOT NULL` | `static/uploads/` માં સેવ ફાઇલનું નામ |
| `is_primary` | `INTEGER` | `NOT NULL, DEFAULT 0` | મુખ્ય ઇમેજ (`1`) કે ગેલેરી ઇમેજ (`0`) |
| `created_at` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | અપલોડ સમય |

##### 5. `cart` (User Shopping Cart)
| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `cart_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | કાર્ટની યુનિક ID |
| `user_id` | `INTEGER` | `NOT NULL, UNIQUE, FK -> users(user_id) ON DELETE CASCADE` | કાર્ટ માલિક યુઝર ID |
| `created_at` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | કાર્ટ બનાવ્યાનો સમય |

##### 6. `cart_items` (Line Items in Cart)
| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `cart_item_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | કાર્ટ આઇટમ ID |
| `cart_id` | `INTEGER` | `NOT NULL, FK -> cart(cart_id) ON DELETE CASCADE` | સંબંધિત કાર્ટ ID |
| `product_id` | `INTEGER` | `NOT NULL, FK -> products(product_id) ON DELETE CASCADE` | પ્રોડક્ટ ID (`UNIQUE(cart_id, product_id)`) |
| `quantity` | `INTEGER` | `NOT NULL, DEFAULT 1, CHECK (quantity >= 1)` | જથ્થો |
| `added_at` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | કાર્ટમાં ઉમેર્યાનો સમય |

##### 7. `orders` (Customer Orders)
| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `order_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | ઓર્ડરની યુનિક ID |
| `buyer_id` | `INTEGER` | `NOT NULL, FK -> users(user_id) ON DELETE CASCADE` | ખરીદદાર યુઝર ID |
| `total_amount` | `DECIMAL(10, 2)` | `NOT NULL, CHECK (total_amount >= 0)` | કુલ ચૂકવવાપાત્ર રકમ |
| `meetup_point` | `VARCHAR(150)` | `DEFAULT 'Central Library Lawn'` | પસંદ કરેલ કેમ્પસ મીટઅપ સ્થળ |
| `delivery_note` | `TEXT` | `NULL` | ખરીદદારની ડિલિવરી સૂચના |
| `order_date` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | ઓર્ડરની તારીખ-સમય |
| `status` | `VARCHAR(30)` | `NOT NULL, DEFAULT 'Confirmed'` | `Confirmed`, `In Progress`, `Delivered`, `Cancelled` |

##### 8. `order_items` (Purchased Items Snapshot)
| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `order_item_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | ઓર્ડર આઇટમ ID |
| `order_id` | `INTEGER` | `NOT NULL, FK -> orders(order_id) ON DELETE CASCADE` | સંબંધિત ઓર્ડર ID |
| `product_id` | `INTEGER` | `NOT NULL, FK -> products(product_id) ON DELETE CASCADE` | ખરીદેલ પ્રોડક્ટ ID |
| `quantity` | `INTEGER` | `NOT NULL, DEFAULT 1, CHECK (quantity >= 1)` | ખરીદેલ જથ્થો |
| `price_at_purchase` | `DECIMAL(10, 2)` | `NOT NULL, CHECK (price_at_purchase >= 0)` | ખરીદી વખતની પ્રોડક્ટ કિંમત |

##### 9. `wishlist` (Saved Products)
| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `wishlist_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | વિશલિસ્ટ ID |
| `user_id` | `INTEGER` | `NOT NULL, FK -> users(user_id) ON DELETE CASCADE` | યુઝર ID |
| `product_id` | `INTEGER` | `NOT NULL, FK -> products(product_id) ON DELETE CASCADE` | પ્રોડક્ટ ID (`UNIQUE(user_id, product_id)`) |
| `added_date` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | ઉમેર્યાની તારીખ |

##### 10. `reviews` (Verified Buyer Product Reviews)
| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `review_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | રિવ્યુ ID |
| `user_id` | `INTEGER` | `NOT NULL, FK -> users(user_id) ON DELETE CASCADE` | રિવ્યુ આપનાર ખરીદદાર ID |
| `product_id` | `INTEGER` | `NOT NULL, FK -> products(product_id) ON DELETE CASCADE` | પ્રોડક્ટ ID |
| `rating` | `INTEGER` | `NOT NULL, CHECK (rating >= 1 AND rating <= 5)` | સ્ટાર રેટિંગ (1 થી 5) |
| `comment` | `TEXT` | `NULL` | રિવ્યુ ટિપ્પણી |
| `review_date` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | રિવ્યુ તારીખ-સમય |

##### 11. `messages` (Direct Buyer-Seller Chat)
| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `message_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | મેસેજ ID |
| `sender_id` | `INTEGER` | `NOT NULL, FK -> users(user_id) ON DELETE CASCADE` | મોકલનાર યુઝર ID |
| `receiver_id` | `INTEGER` | `NOT NULL, FK -> users(user_id) ON DELETE CASCADE` | મેળવનાર યુઝર ID |
| `product_id` | `INTEGER` | `NULL, FK -> products(product_id) ON DELETE SET NULL` | વૈકલ્પિક પ્રોડક્ટ સંદર્ભ |
| `message` | `TEXT` | `NOT NULL` | મેસેજ ટેક્સ્ટ |
| `sent_date` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | મોકલ્યાનો સમય |
| `status` | `VARCHAR(20)` | `NOT NULL, DEFAULT 'unread', CHECK (status IN ('unread', 'read'))` | વાંચન સ્થિતિ |

##### 12. `payments` (Demo Payment Transactions & Audit Logs)
| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `payment_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | પેમેન્ટ ID |
| `order_id` | `INTEGER` | `NULL, FK -> orders(order_id) ON DELETE CASCADE` | ઓર્ડર ID (નિષ્ફળ પેમેન્ટ માટે `NULL`, યુનિક ઇન્ડેક્સ) |
| `user_id` | `INTEGER` | `NULL, FK -> users(user_id) ON DELETE CASCADE` | ચુકવણી કરનાર યુઝર ID |
| `transaction_id` | `VARCHAR(64)` | `NOT NULL, UNIQUE` | યુનિક ટ્રાન્ઝેક્શન ID (`TXN-CM-...`) |
| `amount` | `DECIMAL(10, 2)` | `NOT NULL, CHECK (amount >= 0)` | રકમ (INR ₹) |
| `payment_method` | `VARCHAR(80)` | `NOT NULL` | પદ્ધતિ (UPI, Card, Net Banking, Wallet) |
| `payment_mode` | `VARCHAR(30)` | `NOT NULL, DEFAULT 'Simulated Demo'` | પેમેન્ટ મોડ |
| `failure_reason` | `VARCHAR(255)` | `NULL` | નિષ્ફળ પેમેન્ટનું કારણ |
| `payment_date` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | ટ્રાન્ઝેક્શન સમય |
| `status` | `VARCHAR(30)` | `NOT NULL, DEFAULT 'Completed'` | `Completed`, `Failed`, `Refunded` |

##### 13. `email_otp` (Temporary OTP Verification Records)
| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `otp_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | OTP રેકોર્ડ ID |
| `email` | `VARCHAR(120)` | `NOT NULL, UNIQUE` | વેરિફિકેશન ઈમેલ |
| `otp_hash` | `VARCHAR(255)` | `NOT NULL` | હેશ કરેલ 6-અંકનો OTP |
| `name` | `VARCHAR(100)` | `NOT NULL` | પેન્ડિંગ યુઝરનું નામ |
| `password_hash` | `VARCHAR(255)` | `NOT NULL` | હેશ કરેલ પાસવર્ડ |
| `phone` | `VARCHAR(20)` | `NULL` | ફોન નંબર |
| `role` | `VARCHAR(20)` | `NOT NULL, DEFAULT 'Student'` | રોલ |
| `purpose` | `VARCHAR(20)` | `NOT NULL, DEFAULT 'signup'` | `signup`, `reset`, `change_pwd` |
| `attempts` | `INTEGER` | `NOT NULL, DEFAULT 0` | ખોટા OTP પ્રયાસોની ગણતરી (Max 5) |
| `created_at` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | OTP જનરેટ સમય |
| `expires_at` | `DATETIME` | `NOT NULL` | OTP એક્સપાયરી સમય (+5 મિનિટ) |
| `resend_available_at` | `DATETIME` | `NOT NULL` | રિસેન્ડ કૂલડાઉન સમય (+30 સેકન્ડ) |

##### 14. `product_reports` (Reported Listings Moderation)
| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `report_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | રિપોર્ટ ID |
| `product_id` | `INTEGER` | `NOT NULL, FK -> products(product_id) ON DELETE CASCADE` | રિપોર્ટ કરાયેલ પ્રોડક્ટ ID |
| `reporter_id` | `INTEGER` | `NOT NULL, FK -> users(user_id) ON DELETE CASCADE` | ફરિયાદ કરનાર યુઝર ID |
| `reason` | `VARCHAR(100)` | `NOT NULL` | રિપોર્ટનું કારણ |
| `description` | `TEXT` | `NULL` | વધારાની વિગત |
| `status` | `VARCHAR(30)` | `NOT NULL, DEFAULT 'Pending', CHECK (status IN ('Pending', 'Reviewed', 'Resolved'))` | મોડરેશન સ્થિતિ |
| `admin_action` | `TEXT` | `NULL` | એડમિનની નોંધ / કાર્યવાહી |
| `reviewed_by` | `INTEGER` | `NULL, FK -> users(user_id) ON DELETE SET NULL` | તપાસ કરનાર એડમિન ID |
| `created_at` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | રિપોર્ટ તારીખ |
| `reviewed_at` | `DATETIME` | `NULL` | રિવ્યુ પૂર્ણ થયાની તારીખ |

##### 15. `announcements` (Campus Announcements CMS)
| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `announcement_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | જાહેરાત ID |
| `title` | `VARCHAR(150)` | `NOT NULL` | જાહેરાતનું શીર્ષક |
| `description` | `TEXT` | `NULL` | જાહેરાતની વિગત |
| `image` | `VARCHAR(255)` | `NULL` | જાહેરાત ઇમેજ |
| `start_date` | `DATE` | `NULL` | પ્રદર્શન શરૂ તારીખ |
| `end_date` | `DATE` | `NULL` | પ્રદર્શન સમાપ્તિ તારીખ |
| `is_published` | `INTEGER` | `NOT NULL, DEFAULT 1` | પબ્લિશ્ડ ફ્લેગ |
| `created_by` | `INTEGER` | `NULL, FK -> users(user_id) ON DELETE SET NULL` | બનાવનાર એડમિન ID |
| `created_at` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | બનાવ્યાનો સમય |

##### 16. `offers` (Promotional Offers CMS)
| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `offer_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | ઓફર ID |
| `title` | `VARCHAR(150)` | `NOT NULL` | ઓફરનું શીર્ષક |
| `description` | `TEXT` | `NULL` | ઓફરની વિગત |
| `discount_type` | `VARCHAR(20)` | `NOT NULL, DEFAULT 'percentage', CHECK (discount_type IN ('percentage', 'fixed'))` | ડિસ્કાઉન્ટ પ્રકાર |
| `discount_value` | `DECIMAL(10, 2)` | `NOT NULL, DEFAULT 0, CHECK (discount_value >= 0)` | ડિસ્કાઉન્ટ મૂલ્ય |
| `start_date` | `DATE` | `NULL` | શરૂ તારીખ |
| `expiry_date` | `DATE` | `NULL` | સમાપ્તિ તારીખ |
| `is_active` | `INTEGER` | `NOT NULL, DEFAULT 1` | સક્રિય ફ્લેગ |
| `created_by` | `INTEGER` | `NULL, FK -> users(user_id) ON DELETE SET NULL` | બનાવનાર એડમિન ID |
| `created_at` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | બનાવ્યાનો સમય |

##### 17. `homepage_banners` (Hero/Carousel Banners CMS)
| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `banner_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | બેનર ID |
| `title` | `VARCHAR(150)` | `NOT NULL` | મુખ્ય શીર્ષક |
| `subtitle` | `TEXT` | `NULL` | પેટા-શીર્ષક |
| `button_text` | `VARCHAR(60)` | `NULL` | CTA બટન ટેક્સ્ટ |
| `button_link` | `VARCHAR(255)` | `NULL` | સુરક્ષિત લિંક URL |
| `image` | `VARCHAR(255)` | `NULL` | બેનર ઇમેજ |
| `display_order` | `INTEGER` | `NOT NULL, DEFAULT 1` | પ્રદર્શન ક્રમ |
| `start_date` | `DATE` | `NULL` | શરૂ તારીખ |
| `end_date` | `DATE` | `NULL` | સમાપ્તિ તારીખ |
| `is_active` | `INTEGER` | `NOT NULL, DEFAULT 1` | સક્રિય ફ્લેગ |
| `created_by` | `INTEGER` | `NULL, FK -> users(user_id) ON DELETE SET NULL` | બનાવનાર એડમિન ID |
| `created_at` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | બનાવ્યાનો સમય |

##### 18. `meetup_locations` (Approved Campus Handover Points)
| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `location_id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | લોકેશન ID |
| `location_name` | `VARCHAR(150)` | `NOT NULL, UNIQUE` | મીટઅપ સ્થળનું નામ |
| `description` | `TEXT` | `NULL` | સ્થળની ઓળખ માટે વર્ણન |
| `campus_building` | `VARCHAR(120)` | `NULL` | નજીકનું બિલ્ડિંગ / બ્લોક |
| `is_active` | `INTEGER` | `NOT NULL, DEFAULT 1` | ચેકઆઉટમાં ઉપલબ્ધ ફ્લેગ |
| `created_at` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | બનાવ્યાનો સમય |

---

<div style="page-break-after: always;"></div>

## 8. Screen Layout and User Manual (Actual)

### 8.1 Overall UI Layout Architecture

**CollegeMarket** uses a responsive **Aurora Flow Design System** built on Bootstrap 5 (`static/vendor/bootstrap/bootstrap.min.css`), FontAwesome 6, and Poppins typography (`static/css/style.css`):

1. **Public & Student Storefront Layout (`templates/base.html`):**
   - **Sticky Top Navigation Bar:** Brand logo (`CollegeMarket`), global search bar (`GET /products`), `Explore`, `Sell Item` pill button, live badge counters for `Wishlist`, `Messages` (`#navUnreadMessagesBadge` updated via `/messages/poll`), `Cart`, and User Profile Dropdown (`Dashboard`, `Profile`, `Orders`, `Seller Orders`, `Admin Panel` if Admin, `Logout`).
   - **Animated Aurora Background** (hidden automatically during print via `d-print-none`).
   - **Main Content Container** with Flash Alert Banner area and Footer.

2. **Admin Console Layout (`templates/admin/admin_base.html`):**
   - **Fixed Collapsible Dark-Navy Sidebar (`#cmAdminSidebar`)** with 4 grouped sections:
     - *Overview:* Dashboard (`/admin`)
     - *Management:* Manage Users, Manage Products, Categories, All Orders
     - *Content Management:* Offers & Announcements, Homepage Banners, Meetup Locations
     - *Monitoring:* Payment Logs, Review Moderation, Reported Listings (with live pending badge)
     - *System:* Export Orders CSV, Admin Profile, and pinned Logout button.

---

### 8.2 Step-by-Step User Manual

#### A. For Students (Buyers & Sellers)
1. **Account Registration & Verification:** Open `/register` -> Enter Full Name, College Email, optional Phone, Password (>= 6 chars) -> Submit -> Check inbox for 6-digit OTP -> Enter code at `/verify-otp` within 5 minutes (use Resend after 30s if needed) -> Account activates and logs in automatically.
2. **Buying a Product:** Browse `/` or `/products` -> Use keyword search, category, condition, seller type, price range, and sort filters -> Click a product (`/product/<pid>`) to inspect gallery photos and verified buyer reviews -> Optionally message the seller (`/messages`) or save to Wishlist -> Click **Add to Cart** -> Open `/cart` -> Click **Proceed to Checkout** (`/checkout`) -> Choose an approved **Campus Meetup Point**, enter optional delivery note, pick a Demo Payment Method (`UPI`, `Card`, `Net Banking`, or `Wallet`), and click **Pay Now** -> Print/save the A4 receipt on `/order/<order_id>`.
3. **Selling a Product:** Click **Sell Item** (`/add_product`) -> Enter Product Title, Category, Condition, Selling Price, up to 5 photos, and Description -> Click **Verify & Post Listing** -> Track incoming purchases in **Seller Received Orders** (`/seller/orders`) and update order status (`Confirmed` -> `In Progress` -> `Delivered`).
4. **Profile, Password & Reporting:** Update academic info (Department, Semester, Academic Year, Hostel/Block) at `/profile`, change password via Email OTP, review purchased items on `/product/<pid>`, or report suspicious listings.

#### B. For Campus Administrators
1. Log in with an `Admin` account -> Open **Admin Control Center** (`/admin`).
2. Monitor KPI tiles and Chart.js graphs; click **Download Orders CSV** for spreadsheet export.
3. Manage student accounts (`/admin/users`), official/featured listings (`/admin/products`), categories (`/admin/categories`), campus banners/offers/announcements, and meetup locations.
4. Moderate flagged listings in `/admin/reports` (`Pending` -> `Reviewed` -> `Resolved`) and inappropriate reviews in `/admin/reviews`.

---

### 8.3 Data Entry Screens with Descriptions (Actual)

#### Screen 1: Student Registration Form
- **Route & Template:** `/register` (`templates/register.html`)
- **Purpose:** Collects new student details and triggers 6-digit Email OTP verification before account creation.

```text
+-------------------------------------------------------------------+
|                   [Graduation Cap Badge]                          |
|                   Create Student Account                          |
|          Join your verified campus marketplace community          |
+-------------------------------------------------------------------+
| Full Name * :        [ e.g. Rahul Sharma                       ]  |
| College Email * :    [ rahul@college.com ]  Phone: [ 9876543210 ] |
| Info Chip: New public accounts are registered as College Student  |
| Password * :         [ ••••••  (eye) ]  Confirm *: [ •••••• (eye)]|
| Note: A 6-digit verification code (OTP) will be sent to email.    |
|                    [ Send Verification OTP ]                      |
+-------------------------------------------------------------------+
```

| Field Label | Input `name` | Type | Validation / Rules |
|---|---|---|---|
| Full Name | `name` | `text` | Required |
| College Email Address | `email` | `email` | Required, regex validated, must not already exist as verified |
| Phone / WhatsApp | `phone` | `text` | Optional |
| Password | `password` | `password` | Required, minimum 6 characters |
| Confirm Password | `confirm_password` | `password` | Required, must match `password` |
| CSRF Token | `csrf_token` | `hidden` | Flask-WTF CSRF validation |

---

#### Screen 2: Email OTP Verification & Login Screens
- **Routes & Templates:** `/verify-otp` (`templates/verify_otp.html`), `/login` (`templates/login.html`), `/forgot-password` (`templates/forgot_password.html`), `/reset-password` (`templates/reset_password.html`)
- **Purpose:** Verifies 6-digit OTP within 5 minutes (max 5 attempts, 30-second resend cooldown), authenticates verified users via email or mobile number, and supports anti-enumeration OTP password reset.

| Screen | Input Fields (`name`) | Validation / Behavior |
|---|---|---|
| **Verify OTP** (`verify_otp.html`) | `otp` (`text`, `maxlength=6`, `pattern="[0-9]{6}"`), Resend form (`email` hidden) | Live 05:00 countdown, remaining attempts badge, 30s resend cooldown |
| **Login** (`login.html`) | `email` (Email or Mobile), `password` | Rejects unverified or deactivated (`is_active=0`) accounts |
| **Forgot Password** (`forgot_password.html`) | `email` | Anti-enumeration generic flash message; dispatches reset OTP |
| **Reset Password** (`reset_password.html`) | `otp`, `new_password`, `confirm_password` | Verifies OTP (5 min / 5 attempts) and updates hashed password |

---

#### Screen 3: Sell Product / Add Listing Data Entry Screen
- **Route & Template:** `/add_product` (`templates/add_product.html`) & `/product/edit/<pid>` (`templates/edit_product.html`)
- **Purpose:** Implements the **Sell Branch** (*Enter Product Details -> Validate / Verify Details -> Product Posted & Listed -> Update Product Database*).

```text
+-------------------------------------------------------------------+
| [Sell Branch] List an Item for Sale                               |
+-------------------------------------------------------------------+
| Product Title * :  [ Higher Engineering Mathematics (B.S. Grewal) ]|
| Category * :       [ Select a Category...          v ]            |
| Condition * :      [ Good (Normal wear, fully func) v ]           |
| Selling Price (₹)*:[ ₹ | 350.00 ]   Photos (Up to 5): [Choose...] |
| Item Description:  [ Mention semester, edition, accessories...   ]|
| [Cancel]                              [ Verify & Post Listing ]   |
+-------------------------------------------------------------------+
```

| Field Label | Input `name` | Type | Validation / Rules |
|---|---|---|---|
| Product Title | `product_name` | `text` | Required, minimum 3 characters |
| Category | `category_id` | `select` | Required, must match an active category in `categories` |
| Condition | `condition` | `select` | `New`, `Like New`, `Good`, `Fair` |
| Selling Price (₹) | `price` | `number` | Required, numeric `> 0` |
| Product Photos | `images` | `file (multiple)` | Up to 5 files (`png/jpg/jpeg/gif/webp`), max 5 MB each, Pillow-verified |
| Description | `description` | `textarea` | Optional detailed notes |

---

#### Screen 4: Explore, Search & Filter Screen + Product Detail Actions
- **Routes & Templates:** `/products` (`templates/products.html`), `/product/<pid>` (`templates/product_detail.html`)
- **Purpose:** Implements the **Buy Branch** search/filter bar (`search`, `category`, `condition`, `seller_type`, `min_price`, `max_price`, `sort`) and Product Detail actions (Add to Cart, Add to Wishlist, Chat with Seller, Submit Verified Review `rating` 1–5 + `comment`, and Report Product `reason` + `description`).

---

#### Screen 5: Checkout & Simulated Demo Payment Screen
- **Route & Template:** `/checkout` (`templates/checkout.html`)
- **Purpose:** Collects campus handover meetup location, delivery note, and payment method under replay-protected `checkout_nonce`.

```text
+-------------------------------+-----------------------------------+
| Order Summary & Meetup        | Choose Payment Method (Demo Pay)  |
| - Total Payable: ₹XXX.XX      | [UPI] [Card] [Net Banking] [Wallet]|
| - Student Name / Email (RO)   | Panel Inputs (e.g., GPay / Card / |
| - Meetup Point * [Dropdown v] |   SBI / Paytm Wallet)             |
| - Delivery Note [textarea]    | Demo Outcome: (o) Success ( ) Fail|
|                               | [     Pay Now ₹XXX.XX     ]       |
+-------------------------------+-----------------------------------+
```

| Field Label | Input `name` | Type | Validation / Rules |
|---|---|---|---|
| Replay Guard | `checkout_nonce` | `hidden` | Must match `session['checkout_nonce']` |
| Meetup Point | `meetup_point` | `select` | Required, validated against active `meetup_locations` |
| Delivery Note | `delivery_note` | `textarea` | Optional, max 500 characters |
| Payment Category | `payment_category` | `hidden` | `upi`, `card`, `netbanking`, or `wallet` |
| Sub-inputs | `upi_app`/`upi_id`, `cardholder_name`/`card_number`/`card_expiry`/`card_cvv`, `bank_name`, `wallet_name` | `text`/`radio` | Format-validated (card details never stored in DB) |
| Simulation Mode | `simulate_outcome` | `radio` | `success` or `failed` |

---

#### Screen 6: Student Profile, Academic Info & Live Chat Screens
- **Profile (`/profile` – `templates/profile.html`):** Updates `name`, `phone`, `profile_image`, and (for Students) `department`, `semester`, `academic_year`, `hostel_block`; plus OTP-verified Change Password (`current_password`, `new_password`, `confirm_password`, `otp`).
- **Messages (`/messages` – `templates/messages.html`):** Conversation list + live message thread with `receiver_id`, optional `product_id`, and `message` input, synchronized via `/messages/poll`.

---

#### Screen 7: Admin Management Data Entry Screens
- **Official/Admin Product (`templates/admin/product_form.html`):** Adds/edits Official Store or Student listings with `is_official` and `is_featured` toggles.
- **Categories (`templates/admin/categories.html`):** Create/edit `category_name`, `description`, `icon` (FontAwesome choice), `image`, and `is_active` toggle.
- **Offers & Announcements (`templates/admin/offers_announcements.html`):** Manage promotional `offers` (`title`, `discount_type`, `discount_value`, `start_date`, `expiry_date`) and `announcements` (`title`, `description`, `image`, `start_date`, `end_date`).
- **Homepage Banners (`templates/admin/banners.html`):** Manage hero banners (`title`, `subtitle`, `button_text`, `button_link`, `image`, `display_order`, `start_date`, `end_date`).
- **Meetup Locations (`templates/admin/meetup_locations.html`):** Manage approved campus handover points (`location_name`, `campus_building`, `description`, `is_active`).

---

<div style="page-break-after: always;"></div>

## 9. Reports (Output Design) (Actual)

All reports and output views implemented in **CollegeMarket** are listed below with their exact routes, templates, and output fields:

### Report 1: Printable Official Order Receipt (`templates/order_detail.html` – `/order/<order_id>`)
- **Access:** Buyer, Seller (for their items), or Admin. Includes `@media print` A4 styling (`size: A4; margin: 14mm`) and a **Print / Save PDF Receipt** button (`window.print()`).
- **Output Layout:**

```text
=====================================================================
   CollegeMarket Official Receipt          [Order Confirmed]
   Receipt for Order #ORD-1                Total: ₹250.00
   Date Placed: 2026-11-23 17:00:00
---------------------------------------------------------------------
   BUYER & MEETUP INFORMATION     |  PAYMENT DETAILS
   Name: Aman Singh               |  Payment ID: #PAY-1
   Email: aman@college.com        |  Transaction ID: TXN-CM-SEED-000001
   Meetup: Central Library Lawn   |  Method: UPI (Simulated Demo)
   Note: None                     |  Status: Completed
---------------------------------------------------------------------
   PURCHASED ITEMS
   Product Name                  Seller        Qty   Price     Total
   Digital Multimeter with...    Aman Singh     1    ₹250.00   ₹250.00
---------------------------------------------------------------------
   Subtotal: ₹250.00  |  Platform Fee: FREE  |  Grand Total: ₹250.00
=====================================================================
```

### Report 2: Payment Confirmation & Failure Reports
- **Payment Success (`templates/payment_success.html` – `/payment/success/<tx_id>`):** Displays verified Order ID, unique Transaction ID (`TXN-CM-...`), Payment Method, Amount Paid, Meetup Point, and direct link to printable receipt.
- **Payment Failed (`templates/payment_failed.html` – `/payment/failed/<tx_id>`):** Displays Failed status, Transaction ID, `failure_reason`, confirmation that cart items remain preserved, and a **Retry Checkout** button.

### Report 3: Admin Control Center Analytics Dashboard (`templates/admin/dashboard.html` – `/admin`)
- **6 Real-Time KPI Summary Cards:**
  1. Total Students (`active_students` count)
  2. Total Products (`available_products` count)
  3. Total Orders (`active_orders` & `cancelled_orders`)
  4. Successful Payments (`failed_payments` count)
  5. Net Revenue (`₹` excluding cancelled orders and failed payments)
  6. Open Reports (`pending_reports` badge)
- **3 Interactive Chart.js Visualizations (`chart.umd.min.js`):**
  - *Bar Chart (`categoryChart`):* Category-wise Product Distribution.
  - *Doughnut Chart (`ordersChart`):* Active vs Cancelled Orders.
  - *Doughnut Chart (`paymentsChart`):* Payment Success vs Failure.
- **Live Tables:** Recent 8 Campus Orders & Recent 6 Listings.

### Report 4: Admin Exportable Orders CSV Report (`/admin/export/orders-csv`)
- **Filename:** `collegemarket_orders_report.csv` (`text/csv; charset=utf-8`, protected by `_csv_safe()` against Excel/CSV formula injection).
- **15 Exact Columns:**
  `Order ID`, `Order Date`, `Order Status`, `Buyer Name`, `Buyer Email`, `Buyer Phone`, `Products`, `Total Amount (INR)`, `Meetup Point`, `Delivery Note`, `Transaction ID`, `Payment Method`, `Payment Mode`, `Payment Status`, `Payment Date`.

### Report 5: Admin Audit & Moderation Reports
- **All Orders (`templates/admin/orders.html` – `/admin/orders`):** Searchable/filterable order list with buyer, meetup point, payment summary, and admin status update controls.
- **Demo Payment Transaction Logs (`templates/admin/payments.html` – `/admin/payments`):** Read-only audit table showing `Transaction ID`, `Order`, `Student Buyer`, `Method & Mode`, `Amount`, `Status` (`Completed`/`Failed`/`Refunded`), and `Date & Time`.
- **Reported Listings Queue (`templates/admin/reports.html` – `/admin/reports`):** Lists `#REP-<id>`, status (`Pending`/`Reviewed`/`Resolved`), Product & Seller, Reporter & Reason, Admin Moderation Note, and Remove Listing action.
- **Review Moderation (`templates/admin/reviews.html` – `/admin/reviews`):** Filterable table of all student ratings & comments with delete moderation control.

### Report 6: Student Orders & Seller Received Orders Reports
- **My Orders (`templates/orders.html` – `/orders`):** Buyer's purchase history, status badges, meetup points, cancel option (for `Confirmed`/`In Progress`), and receipt link.
- **Seller Received Orders (`templates/seller_orders.html` – `/seller/orders`):** Incoming sales for each seller showing buyer contact info, meetup point, delivery note, sold items total, message buyer button, and status update selector (`Confirmed`, `In Progress`, `Delivered`).

---

<div style="page-break-after: always;"></div>

## 10. Test Cases

The following test cases map directly to the implemented `unittest` test suites in `test_marketplace.py`, `test_otp_verification.py`, and `test_features_and_security.py`. *(Note: Static inspection confirmed 59 test methods across these 3 files; live execution on this host requires installing the packages in `requirements.txt` into the active Python environment.)*

| Test ID | Module | Test Scenario | Input / Action | Expected Result | Source Reference |
|---|---|---|---|---|---|
| **TC-01** | Database & Schema | Schema & Foreign Keys check | Initialize DB via `init_db()` | All tables created with `PRAGMA foreign_keys = ON` | `test_marketplace.py::test_01_schema_and_keys` |
| **TC-02** | Authentication | Password hashing & role storage | Register/seed users | Passwords stored hashed (not plaintext); `role` set properly | `test_marketplace.py::test_02_password_hashing_and_user_roles` |
| **TC-03** | Security / Auth | Public register ignores Admin role | `POST /register` with `role=Admin` | Account created strictly as `Student` | `test_features_and_security.py::test_01_public_register_ignores_admin_role` |
| **TC-04** | Email OTP | Registration generates OTP | `POST /register` with valid student email | 6-digit OTP hashed in `email_otp`; HTML email dispatched; redirects to `/verify-otp` | `test_otp_verification.py::test_01_otp_registration_flow` |
| **TC-05** | Email OTP | Valid OTP completes registration | `POST /verify-otp` with valid 6-digit OTP | User inserted (`is_verified=1`), cart created, user logged in | `test_otp_verification.py::test_02_otp_verification_success` |
| **TC-06** | Email OTP | Brute-force attempt limit | Enter wrong OTP 5 times | Attempts incremented; after 5 failures session & OTP invalidated | `test_otp_verification.py::test_03_incorrect_attempts_limit_enforced` |
| **TC-07** | Email OTP | OTP expiration check | Submit OTP after `expires_at` (>5 min) | Rejected as expired; account not created | `test_otp_verification.py::test_04_otp_expiration_enforced` |
| **TC-08** | Email OTP | Resend cooldown & new OTP | `POST /resend-otp` before & after 30s | Blocked during 30s cooldown; new OTP sent after cooldown | `test_otp_verification.py::test_05_resend_cooldown_and_new_otp` |
| **TC-09** | Email OTP | SMTP failure rollback | Simulate SMTP disconnect during `/register` | Pending `email_otp` row rolled back; meaningful error shown | `test_otp_verification.py::test_11_smtp_failure_rolls_back_and_shows_error` |
| **TC-10** | Auth / Login | Login via email or mobile | `POST /login` with email or phone | Authenticates verified active user without extra OTP | `test_otp_verification.py::test_08_direct_login_with_email_or_mobile_no_otp` |
| **TC-11** | Auth / Reset | Forgot & reset password anti-enumeration | `POST /forgot-password` for unknown/valid email | Generic message shown; valid OTP resets password | `test_features_and_security.py::test_02_forgot_and_reset_password_anti_enumeration` |
| **TC-12** | Sell Branch | Add product validation & listing | `POST /add_product` with valid fields & images | Product saved with `status='available'`, gallery saved in `product_images` | `test_marketplace.py::test_04_sell_branch_flow` |
| **TC-13** | Sell Branch | Multi-image cleanup & relist guard | Delete/edit product; attempt accidental relist | Unused images deleted; sold-by-order item requires explicit confirmation | `test_features_and_security.py::test_03_prevent_accidental_relist_without_explicit_confirmation` |
| **TC-14** | Buy Branch | Search, filter & pagination | `GET /products?search=...&category=...&page=2` | Parameterized SQL returns matching available items, 9 per page | `test_features_and_security.py::test_09_pagination_and_error_pages` |
| **TC-15** | Cart & Wishlist | Guard against buying sold/own item | Add sold item or own item to cart / move from wishlist | Blocked with danger flash message; cart unchanged | `test_features_and_security.py::test_04_prevent_buying_sold_product_and_wishlist_move_guards` |
| **TC-16** | Checkout & Pay | All 4 demo payment methods | `POST /checkout` via UPI, Card, Net Banking, Wallet | Order created (`Confirmed`), unique `TXN-CM-...` generated, product marked `sold` | `test_features_and_security.py::test_02_all_four_demo_payment_methods_and_tx_ids` |
| **TC-17** | Checkout & Pay | Simulated payment failure & retry | `POST /checkout` with `simulate_outcome=failed` | `Failed` log recorded in `payments`; no order created; cart preserved | `test_features_and_security.py::test_03_failed_payment_and_retry_flow` |
| **TC-18** | Security / Pay | Duplicate submit & unauthorized access | Resubmit old `checkout_nonce` or view other's receipt | Duplicate checkout blocked; unauthorized receipt returns 403/redirect | `test_features_and_security.py::test_04_unauthorized_payment_access_and_duplicate_submit_prevention` |
| **TC-19** | Orders | Seller status update & buyer cancel | Seller updates `In Progress`->`Delivered`; Buyer cancels | Status updated; cancellation restores product to `available` & payment `Refunded` | `test_features_and_security.py::test_03_checkout_meetup_delivery_seller_orders_and_cancellation` |
| **TC-20** | Reviews | Verified buyer review enforcement | Submit review before vs after purchasing product | Non-buyers blocked; verified buyer saves 1–5 star review | `test_marketplace.py::test_06_direct_review_flow` |
| **TC-21** | Messaging | Product-context live chat & polling | Send message with `product_id` & poll `/messages/poll` | Message delivered with product context; unread count synced | `test_features_and_security.py::test_03_live_chat_polling_and_unread_sync` |
| **TC-22** | Profile | Academic info & OTP password change | Update Dept/Sem/Year/Hostel & change password | Academic info saved for Students (excluded for Admin); password requires OTP | `test_features_and_security.py::test_06_profile_change_password_otp_flow_and_security` |
| **TC-23** | Security | CSRF & HTTP method enforcement | `POST` without CSRF token; `GET` on POST-only routes | Returns 400 CSRF error / 405 Method Not Allowed | `test_features_and_security.py::test_08_csrf_protection_enforced` |
| **TC-24** | Security | Immediate logout on deactivation | Admin deactivates logged-in user (`is_active=0`) | Active session invalidated on user's next request | `test_features_and_security.py::test_08_immediate_logout_after_user_deactivation` |
| **TC-25** | Moderation | Product report & admin resolution | Student reports listing; Admin updates status | Report saved (`Pending`); Admin marks `Reviewed`/`Resolved` with action note | `test_features_and_security.py::test_04_product_reporting_and_admin_report_management` |
| **TC-26** | Admin CMS | Banners, offers, announcements, meetup points | Admin creates/toggles CMS records & meetup points | Active items appear on `/` and `/checkout` within date window | `test_features_and_security.py::test_03_announcements_offers_banners_and_homepage_visibility` |
| **TC-27** | Admin Reports | Dashboard charts & CSV formula safety | Order by buyer named `=CMD()`; export `/admin/export/orders-csv` | Charts render counts accurately; dangerous CSV prefix escaped (`'=CMD()`) | `test_features_and_security.py::test_09_admin_dashboard_charts_and_csv_formula_safety` |
