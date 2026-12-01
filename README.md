# Tietoliikenteen sovellusprojekti

Langaton anturidatan keräys- ja tallennusjärjestelmä, joka hyödyntää Nordic nRF5340DK -alustaa, Bluetooth Low Energy (BLE) -tiedonsiirtoa, Raspberry Pi -yhdyskäytävää sekä MySQL-tietokantaa. Järjestelmän tavoitteena on kerätä kiihtyvyysanturidataa ja tarjota rajapinnat datan jatkokäsittelyyn sekä koneoppimissovelluksiin.

## Projektin tavoite

Projektin tavoitteena oli toteuttaa järjestelmä, joka:

- Mittaa kiihtyvyysdataa ADXL335 (GY-61) -anturilta
- Välittää datan Bluetooth Low Energyn avulla Raspberry Pi -reitittimelle
- Tallentaa vastaanotetun datan MySQL-tietokantaan
- Tarjoaa HTTP- ja TCP-pohjaiset rajapinnat datan hakemista varten
- Mahdollistaa datan keräämisen koneoppimismallien opettamiseen

Lisäominaisuutena toteutettiin kynään kiinnitettävä mittauslaite, jonka avulla voidaan kerätä liikedataa käsin piirrettyjen kuvioiden tunnistamista varten.

## Projektin suunnittelu ja valmistelu sekä Projektin arkkitehtuuri (v0.1)

<img width="810" height="530" alt="image" src="https://github.com/user-attachments/assets/a3c8358d-fa6a-4a8c-9b95-ff5423389945" />
---

## Käytetyt teknologiat
| Komponentti           | Teknologia                    |
|-----------------------|-------------------------------|
| Sulautettu alusta     | Nordic nRF5340DK              |
| Kiihtyvyysanturi      | ADXL335 (GY-61)               |
| Langaton tiedonsiirto | Bluetooth Low Energy 5.0      |
| IoT-yhdyskäytävä      | Raspberry Pi                  |
| Tietokanta            | MySQL                         |
| Rajapinnat            | HTTP, TCP Socket              |
| Ohjelmointikielet     | Python, C                     |
| Ohjelmointikirjastot  | Bleak, mysql-connector-python |

## Analogisen datan keräys
Viikon 2 tavoitteena oli siirtää kiihtyvyysanturin data (x,y,z) Bluetooth Low Energy (BLE) - yhteyden yli puhelimeen tai tietokoneeseen. Osana viikon 2 toteutusta jokainen projektin tekijä suoritti Nordic Academyn - Bluetooth Fundamentals -verkkokurssin.

Lisäominaisuutta varten datan keräys suoritettiin harjoituskoodien jälkeen nRF Connect SDK Intermediate -verkkokurssin Lesson 6 (Analog-to-digital converter (ADC)) Exercise 3 (Interfacing with ADC using nrfx drivers and TIMER/PPI) koodipohjan päälle. Tämä mahdollisti nopeamman datan keräyksen kahden puskurin (ping-pong -keräys) ja Advanced moden avulla. Advanced mode yhdistää laitteistotason ajastimen, ADC:n ja EasyDMA:n. Ajastin laukaisee ADC:n automaattisesti taustalla ja ADC tallentaa tulokset suoraan RAM-muistiin puskuriin herättämättä prosessoria. Prosessori herää vasta sitten, kun koko puskuri on täynnä, jolloin prosessori voi lähettää sen kerralla Bluetoothilla. Puskurin kooksi valittiin 240 tavua, joka mahtuu BLE pakettirajaan. Tällä ratkaisulla onnistuimme keräämään 16 000 näytettä sekunnissa.

## BLE tiedonsiirto
Anturidata lähetetään BLE-notifikaatioina 241 tavun paketeissa.

### Paketin rakenne:
| Offset  | Arvo   | Datatyyppi | Koko (tavuina) | Kuvaus                     |
|---------|--------|------------|----------------|----------------------------|
| 0       | Suunta | uint8_t    | 1              | Käyttäjän valitsema suunta |
| 1-2     | X0     | uint16_t   | 2              | Kiihtyvyysanturin x-arvo   |
| 3-4     | Y0     | uint16_t   | 2              | Kiihtyvyysanturin y-arvo   |
| 5-6     | Z0     | uint16_t   | 2              | Kiihtyvyysanturin z-arvo   |
| ...     | ...    | ...        | ...            | ...                        |
| 235-236 | X39    | uint16_t   | 2              | Kiihtyvyysanturin x-arvo   |
| 237-238 | Y39    | uint16_t   | 2              | Kiihtyvyysanturin y-arvo   |
| 239-240 | Z39    | uint16_t   | 2              | Kiihtyvyysanturin z-arvo   |

Jotta BLE stack kykeni lähettämään suuria paketteja tarpeeksi nopeasti, tuli oletusasetuksia
muuttaa. Tämä onnistui connection parametrien avulla. Apuna käytetiin BLE Fundamentals kurssin
Lesson 3 Exercise 4 tehtävää. Tärkeimmät asetukset olivat:
| Parametri           | Arvo   |
|---------------------|--------|
| Connection Interval | 7.5 ms |
| Data Length         | 251 B  |
| ATT MTU             | 247 B  |
| PHY Mode            | 2M     |

Huomioitavaa on, että asetukset eivät ole pelkästään nrf5340 alustan
päätettävissä, vaan ne täytyy neuvotella "central" -laitteen kanssa, eli laitteen
joka ottaa datan vastaan.

## Python ohjelmat ja rajapinnat
### python_ble_csv_client
Viikolla 2 toteutetut python koodit. Tässä kansiossa on kolme eri
python scriptiä, jotka hyödyntävät Bleak kirjastoa: scanner.py,
timer_client.py ja ble_csv_client.py. 

#### scanner.py
Skannaa bluetooth laitteita ja tulostaa niiden nimet ja osoitteet
terminaaliin.

#### timer_client.py
Nappaa nrf5340 laitteen lähettämiä BLE paketteja ja tallentaa näytteet
.csv tiedostoon. Käyttää ajastinta joka lopettaa pakettien nappaamisen
kun annettu aika on kulunut. Tätä ohjelmaa ei kuitenkaan lopulta
käytetty mihinkään, sillä ajastimeen perustuvalla ohjelmalla ei voinut
luotettavasti saada napattua juuri oikeaa määrää näytteitä.

Ohjelman toimintaa voi säätää .env tiedoston avulla muuttujilla:
```
DEVICE_ADDR=""
```
- BLE laitteen (nrf5340) bluetooth osoite.
```
CHARACTERISTIC_UUID=""
```
- Kiihtyvyysdatan characteristic uuid koodi.
```  
PACKET_DATA_LEN_BYTES=""
```
- BLE paketin koko tavuina.
```  
TIMER_SECONDS=""
```
- Kuinka kauan ohjelma nappaa paketteja.

#### ble_csv_client.py
Nappaa nrf5340 laitteen lähettämiä BLE paketteja ja tallentaa näytteet
.csv tiedostoon. Käyttäjä voi itse määritellä kuinka monta yksittäistä
näytettä (x,y,z kolmiarvoa) haluaa napata. Näytteet tallennetaan .csv
tiedostoon.

Ohjelman toimintaa voi säätää .env tiedoston avulla muuttujilla:
```
DEVICE_ADDR=""
```
- BLE laitteen (nrf5340) bluetooth osoite.
```
CHARACTERISTIC_UUID=""
```
- Kiihtyvyysdatan characteristic uuid koodi.
```
PACKET_DATA_LEN_BYTES=""
```
- BLE paketin koko tavuina.
```
MAX_SAMPLE_COUNT=""
```
- Kuinka monta yksittäistä (x,y,z) näytettä halutaan napata.

### python_ble_sql_client
Viikolla 3 toteutettu ohjelma. Vastaanottaa Nordic alustan (nRF5340dk)
lähettämää BLE dataa, ja tallentaa sen MySQL tietokantaan. Ohjelmassa
pyrittiin erottelemaan BLE pakettien vastaanottaminen ja tietokantaan
tallentaminen omille säikeille, niin että ne eivät hidastaisi
toisiaan. Tämä onnistui Bleak kirjaston ja asyncio kirjaston avulla.
Apuna käytettiin myös myql-connector python kirjastoa.

Ohjelman toimintaa voi säätää .env tiedoston avulla muuttujilla:
```
DEVICE_ADDR=""
```
- BLE laitteen (nrf5340) bluetooth osoite.
```
CHARACTERISTIC_UUID=""
```
- Kiihtyvyysdatan characteristic uuid koodi.
```
PACKET_DATA_LEN_BYTES=""
```
- BLE paketin koko tavuina.  
```
MAX_SAMPLE_COUNT=""
```
- Kuinka monta yksittäistä (x,y,z) näytettä halutaan napata.
```
MYSQL_ADDR=""
```
- MySQL tietokannan IP osoite.
```
MYSQL_PORT=""
```
- MySQL tietokannan portti.
```
MYSQL_USER=""
```
- MySQL tietokannan käyttäjänimi.
```
MYSQL_PASS=""
```
- MySQL tietokannan käyttäjän salasana.
```
MYSQL_DB_NAME=""
```
- MySQL tietokannan nimi.

### python_sql_client
Viikolla 3 toteutettu python ohjelma, joka hakee dataa suoraan
MySQL tietokannasta (10 riviä) ja tulostaa ne terminaaliin.

Ohjelman toimintaa voi säätää .env tiedoston avulla muuttujilla:
```
MYSQL_ADDR=""
```
- MySQL tietokannan IP osoite.
```
MYSQL_PORT=""
```
- MySQL tietokannan portti.
```
MYSQL_USER=""
```
- MySQL tietokannan käyttäjänimi.
```
MYSQL_PASS=""
```
- MySQL tietokannan käyttäjän salasana.
```
MYSQL_DB_NAME=""
```
- MySQL tietokannan nimi.

### python_tcp_client
Viikolla 3 toteutettu TCP-asiakasohjelma, joka hakee
HTTP protokollaa käyttäen dataa omalta serveriltä.
Serverillä oleva php script antaa anturimittausdataa, jonka
sitten asiakasohjelma tallentaa .csv tiedostoon.

### python_tcp_socket_client
Viikolla 4 toteutettu TCP socket ohjelma, joka
yhdistää palvelimen tcp porttiin 20000, ja lähettää sinne
oman id numeron. Palvelimella pyörivä ohjelma lähettää id:tä
vastaavaa dataa takaisin. Tämä data tallennetaan tekstitiedostoon.

### python_ble_binary_client
Viikolla 5 toteutettu ohjelma, joka on muuten samankaltainen kuin
viikolla 2 toteutettu python_ble_csv_client, mutta tallentaa datan
binäärimuodossa (.npy) tiedostoon. Optimoitu niin että bluetooth
pakettien nappaaminen on mahdollisimman tehokasta, jotta pysytään
suuren näytteenottotaajuuden mukana. Ohjelmaa käytettiin datan
keräämiseen koneoppimismallia varten.

Ohjelman toimintaa voi säätää .env tiedoston avulla muuttujilla:
```
DEVICE_ADDR=""
```
- BLE laitteen (nrf5340) bluetooth osoite.
```
CHARACTERISTIC_UUID=""
```
- Kiihtyvyysdatan characteristic uuid koodi.
```
PACKET_DATA_LEN_BYTES=""
```
- BLE paketin koko tavuina.
```
MAX_SAMPLE_COUNT=""
```
- Kuinka monta yksittäistä (x,y,z) näytettä halutaan napata.
```
LABEL=""
```
- Minkä nimiseen alikansioon data halutaan tallentaa.

## Kmeans Pythonilla (kmeans_t kansio)
Projektissa perehdyttiin kmeans algoritmiin, jota käytettiin kiihtyvyysanturidatan luokitteluun. Tavoitteena oli toteuttaa kmeans itse Python ohjelmointi kielellä, joka luki itse kerättyjä kiihtyvyysanturinäytteitä. Ohjelma luokitteli annetun datan 6 eri lokeroon (klusteriin), jotka vastaavat kiihtyvyysanturin kuutta eri suuntaa (X_DOWN, X_UP, Y_DOWN, Y_UP, Z_DOWN, Z_UP). Ohjelma tuotti keskipisteet.h tiedoston, jota käytettiin myöhemmin kmeansin toteuttamiseksi Nordicin alustalla. Alla esimerkki ohjelman toiminnasta yksinkertaisella random testidatalla.

### Keskipisteiden valinta
Valitaan kuinka monta klusteria (cluster, "k") datasta halutaan tunnistaa. Tässä ohjelmassa tämä arvo on 6, ja se perustuu käyttämiemme suuntien määrään, joita projektissamme on 6 kappaletta. Haluamme siis jaotella datamme 6 eri klusteriin (suuntaan). Valitaan satunnaiset "k" kappaletta klustereiden keskipisteitä (centroid) näytteistä (X).
<img width="995" height="745" alt="image" src="https://github.com/user-attachments/assets/fdb6d6bd-b892-4f64-b369-2de121a7f36d" />

### Sijoitetaan datapisteet klustereihin
Mitataan datapisteen eli näytteen etäisyys jokaiseen klusteriin. Tämä tapahtuu mittaamalla datapisteen euklidinen etäisyys klustereiden centroideihin. Datapiste lokeroidaan siihen klusteriin, johon sillä on lyhin etäisyys. Tämä tehdään jokaiselle datapisteelle niin, että lopulta kaikki datapisteet kuuluvat johonkin klusteriin.
<img width="991" height="740" alt="image" src="https://github.com/user-attachments/assets/7204cbda-9a82-4f9e-a00e-491757558378" />

### Säädetään keskipisteitä
Lasketaan jokaisen klusterin datapisteiden keskiarvo. Tästä keskiarvosta tulee klusterin uusi keskipiste eli centroid. Tätä ja edellistä vaihetta toistetaan kunnes klustereiden centroidit eivät enää muutu. Tällöin olemme saavuttaneet konvergenssin ("convergence").

### Arvioidaan tulosta
Arvioidaan (assess) klusteroinnin laatua laskemalla klustereiden variaatio. Ensin lasketaan klustereiden sisältämien datapisteiden etäisyydet klustereiden keskipisteisiin. Etäisyydet korotetaan toiseen potenssiin. Tulokset summataan yhteen. Mitä alhaisempi tulos on, sitä paremmin klusterointi onnistui.
Tätä koko prosessia toistetaan kunnes olemme tyytyväisiä. Jokaisella kierroksella laskettua variaatiota verrataan aiempaan kierrokseen, ja mikäli se on alhaisempi, nykyisen kierroksen klusteroinnista tulee uusi paras tulos. Lopulliset keskipisteet tallennetaan keskipisteet.h tiedostoon. Alla esimerkki algoritmin tuottamasta keskipisteet.h tiedostosta, johon käytettiin oikeaa anturista kerättyä dataa.
<img width="352" height="195" alt="image" src="https://github.com/user-attachments/assets/9ace6788-efe1-4391-bf41-385a7ab6caa4" />


## Kmeans Nordic alustalla (viikko_6_kmeans kansio)
Kmeans algoritmin toteuttamiseen Nordicilla käytettiin aiemmin Pythonilla tuotettua keskipisteet.h tiedostoa. Ohjelma prosessoi kiihtyvyysanturista luettua dataa, lokeroi sen keskipisteet.h tiedoston avulla, ja lähettää tuloksena saadun confusion matrix taulukon sarjaportista Python ohjelmalle visualisointia varten. Alla olevassa esimerkissä näkyy ohjelman toiminta:

Serial output, jossa näkyy että ohjelma lukee anturiarvoja joissa Z on suurin:
```
x: 1625, y: 1728, z: 2065
Classified 40 measurements. Press Button 4 to sent via serial.Confusion matrix =
cp1 cp2 cp3 cp4 cp5 cp6
cp1 0   0   0   0   0   0
cp2 0   0   0   0   0   0
cp3 0   0   0   0   0   0
cp4 0   0   0   0   0   0
cp5 0   0   0   0   120   0
cp6 0   0   0   0   0   0
```

Python ohjelman tuottama confusion matrix:
<img width="796" height="582" alt="image" src="https://github.com/user-attachments/assets/06cb1622-5524-431c-a7da-eb3e0bda0cfd" />



## Palvelimet, tietokannat ja raspberry PI reititin
Projektissa oli käytössä kaksi virtuaalista Ubuntu palvelinta.
Toinen oli tarkoitettu testikäyttöön ja toinen tuotantoon. Palvelimille
asennettiin MySQL tietokannat.

Raspberry PI toimi palvelimien ja nrf5340 laitteen välissä. Sen
tehtävänä oli vastaanottaa BLE dataa, välittää anturidata
palvelimille, jotka sitten tallensivat sen tietokantaan.

## Koneoppimissovellus
<Tähän voisi kirjoittaa koneoppimismallista jotain>
