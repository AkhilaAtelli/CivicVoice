
import subprocess
import tempfile
import sys
from flask import after_this_request, send_file
from flask import Flask, render_template, request, jsonify
import sqlite3
import os
import uuid
import re
import unicodedata
from datetime import datetime

app = Flask(__name__)

# --------------------------------------------------
# DATABASE SETUP
# --------------------------------------------------

DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "database",
    "complaints.db"
)

os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)


# --------------------------------------------------
# MULTILINGUAL CIVIC ISSUE KEYWORDS
# --------------------------------------------------
  
CATEGORIES = {

    "water": [
        # English
        "water", "drinking water", "water supply", "water shortage",
        "no water", "tap water", "bore water", "water tanker",
        "water pipeline", "water leakage", "pipe leakage",
        "water problem", "water not coming", "water stopped",
        "water supply stopped", "water supply problem",
        "no drinking water", "dirty drinking water",
        "contaminated water", "low water pressure", "water wastage",

        # Telugu
        "నీళ్లు", "నీరు", "నీటి", "నీటి సమస్య",
        "నీటి సరఫరా", "తాగునీరు", "మంచినీరు",
        "మంచినీటి సరఫరా", "నీళ్లు రావడం లేదు",
        "నీరు రావడం లేదు", "నీటి సరఫరా లేదు",
        "నీటి సరఫరా ఆగిపోయింది", "వాటర్",
        "వాటర్ సప్లై", "వాటర్ సమస్య",
        "వాటర్ సప్లై ఆగిపోయింది", "సప్లై ఆగిపోయింది",
        "నీళ్లు ఆగిపోయాయి", "నీటి పైపు",
        "పైపు లీక్", "నీటి పైప్ లీక్ అవుతోంది",
        "కలుషిత నీరు", "మురికి నీరు",
        "తాగడానికి నీళ్లు లేవు", "బోరు నీళ్లు",
        "ట్యాంకర్ నీళ్లు",

        # Roman Telugu
        "neellu", "nillu", "neeru", "neeti",
        "manchi neellu", "manchi neeru",
        "neeti samasya", "neella samasya",
        "neellu levu", "neeru ledu",
        "neellu ravatledu", "neellu raavatledu",
        "neellu raavatam ledu", "water ravatledu",
        "water raavatledu", "supply agipoyindi",
        "water supply agipoyindi",
        "neeti saraphara agipoyindi",
        "pipe leak avutundi", "neellu leak avutunnayi",
        "taaguneeru", "bore water problem",

        # Hindi
        "पानी", "पानी की समस्या", "पानी नहीं आ रहा",
        "पानी नहीं आता", "पानी की सप्लाई",
        "पानी की आपूर्ति", "पानी की कमी",
        "पीने का पानी", "पीने के पानी की समस्या",
        "नल में पानी नहीं", "नल का पानी",
        "पानी बंद हो गया", "पानी की पाइप",
        "पाइप में लीकेज", "पानी की पाइपलाइन",
        "पाइप टूट गई", "पानी बह रहा है",
        "पानी बर्बाद हो रहा है", "गंदा पानी",
        "दूषित पानी", "कम पानी आ रहा है",
        "टैंकर का पानी", "बोरवेल का पानी"
    ],

    "garbage": [
        # English
        "garbage", "trash", "waste", "rubbish",
        "litter", "dustbin", "dumping",
        "garbage collection", "waste collection",
        "garbage problem", "garbage not collected",
        "waste not collected", "overflowing dustbin",
        "garbage pile", "plastic waste", "food waste",
        "open dumping", "garbage on road",
        "dirty surroundings", "unclean street",
        "waste disposal",

        # Telugu
        "చెత్త", "చెత్త సమస్య", "చెత్త కుప్ప",
        "చెత్త సేకరణ", "చెత్త తీయడం లేదు",
        "చెత్త పేరుకుపోయింది", "చెత్త వేయడం",
        "రోడ్డుపై చెత్త", "ప్లాస్టిక్ చెత్త",
        "చెత్త బుట్ట", "చెత్త బుట్ట నిండిపోయింది",
        "వ్యర్థాలు", "చెత్త తొలగించడం లేదు",
        "పరిసరాలు అపరిశుభ్రంగా ఉన్నాయి",

        # Roman Telugu
        "chetta", "chettha", "kachra",
        "chetta samasya", "chetta perukupoyindi",
        "chetta teeyatledu", "chetta teesukellatledu",
        "road meeda chetta", "chetta veyadam",
        "dustbin nindipoyindi", "kachra jama ayyindi",
        "parisaralu shubhranga levu",

        # Hindi
        "कचरा", "कूड़ा", "कूड़ेदान", "कचरे की समस्या",
        "कचरा नहीं उठाया जा रहा", "कूड़ा नहीं उठाया जा रहा",
        "सड़क पर कचरा", "सड़क पर कूड़ा",
        "कचरा जमा हो गया", "कचरा फैला हुआ है",
        "कूड़ेदान भर गया", "कूड़ेदान साफ नहीं है",
        "कचरा गाड़ी नहीं आई", "कचरा संग्रह नहीं हो रहा",
        "प्लास्टिक का कचरा", "खाने का कचरा",
        "गंदगी फैली हुई है", "कचरा हटाना चाहिए",
        "कचरे का ढेर", "कूड़ा फेंका जा रहा है"
    ],

    "roads": [
        # English
        "road", "roads", "pothole", "potholes",
        "damaged road", "broken road", "bad road",
        "road damage", "road repair", "road construction",
        "road not repaired", "uneven road",
        "cracked road", "broken pavement",
        "footpath", "sidewalk", "speed breaker",
        "road erosion", "road surface damaged",
        "open manhole on road",

        # Telugu
        "రోడ్డు", "రోడ్లు", "గుంత", "గుంతలు",
        "రోడ్డుపై గుంతలు", "దెబ్బతిన్న రోడ్డు",
        "పాడైన రోడ్డు", "రోడ్డు సమస్య",
        "రోడ్డు మరమ్మతులు", "రోడ్డు వేయాలి",
        "రోడ్డు బాగాలేదు", "రోడ్డు పగిలిపోయింది",
        "ఫుట్ పాత్", "కాలిబాట",
        "స్పీడ్ బ్రేకర్", "రోడ్డు నిర్మాణం",

        # Roman Telugu
        "roadu", "roadlu", "gunta", "guntalu",
        "road meeda guntalu", "road baledu",
        "road paad aipoyindi", "road damage ayyindi",
        "road repair cheyyali", "roadu veyali",
        "guntalu unnayi", "footpath problem",

        # Hindi
        "सड़क", "सड़कें", "रोड", "रोड की समस्या",
        "सड़क की समस्या", "सड़क खराब है",
        "सड़क टूटी हुई है", "सड़क पर गड्ढे",
        "गड्ढे", "सड़क में गड्ढे हैं",
        "सड़क की मरम्मत", "सड़क ठीक नहीं है",
        "टूटा हुआ रास्ता", "खराब रास्ता",
        "फुटपाथ", "फुटपाथ टूटा हुआ है",
        "सड़क निर्माण", "स्पीड ब्रेकर की समस्या",
        "सड़क पर मैनहोल खुला है"
    ],

    "drainage": [
        # English
        "drain", "drainage", "sewage", "sewer",
        "manhole", "blocked drain", "drain blockage",
        "drain overflow", "sewage overflow",
        "drain water", "wastewater", "dirty drainage",
        "open drain", "broken drain",
        "drain not cleaned", "drain cleaning",
        "bad smell from drain", "sewage leakage",
        "water logging", "stagnant dirty water",

        # Telugu
        "మురుగు", "మురుగు నీరు", "డ్రైనేజ్",
        "డ్రైనేజ్ సమస్య", "మురుగు కాలువ",
        "కాలువ", "కాలువ పొంగిపోతోంది",
        "డ్రైనేజ్ బ్లాక్ అయింది",
        "మురుగు నీరు రోడ్డుపైకి వస్తోంది",
        "మురుగు నీరు నిలిచిపోయింది",
        "మురుగు కాలువ శుభ్రం చేయాలి",
        "మ్యాన్ హోల్", "మురుగు పైపు",
        "దుర్వాసన వస్తోంది", "నీరు నిలిచిపోయింది",

        # Roman Telugu
        "murugu", "murugu neeru", "kalava",
        "nala", "drain block ayyindi",
        "drainage block ayyindi",
        "murugu neeru vastundi",
        "murugu neeru road meeda vastundi",
        "kalava pongipoyindi",
        "drain clean cheyyatledu",
        "drain nindipoyindi",
        "murugu samasya", "manhole open undi",

        # Hindi
        "नाली", "नालियां", "नाली की समस्या",
        "नाली जाम है", "नाली बंद है",
        "नाली का पानी", "नाली का गंदा पानी",
        "नाली ओवरफ्लो", "नाली भर गई है",
        "नाली साफ नहीं है", "नाली की सफाई",
        "सीवर", "सीवेज", "सीवर लाइन",
        "सीवर जाम है", "मैनहोल खुला है",
        "गंदा पानी सड़क पर", "नाली से बदबू आ रही है",
        "गंदा पानी जमा हो गया है",
        "जल निकासी की समस्या"
    ],

    "streetlights": [
        # English
        "streetlight", "streetlights", "street light",
        "street lights", "street lamp", "road light",
        "road lights", "lamp post", "street bulb",
        "street light not working", "street light off",
        "no street light", "broken street light",
        "street light repair", "dark street",
        "no lighting on road", "public lighting",

        # Telugu
        "వీధి దీపం", "వీధి దీపాలు",
        "వీధి లైట్లు", "స్ట్రీట్ లైట్",
        "రోడ్డు లైట్", "లైట్ వెలగడం లేదు",
        "వీధిలో చీకటిగా ఉంది",
        "వీధి దీపాలు పనిచేయడం లేదు",
        "లైట్ పాడైంది", "లైట్లు ఆగిపోయాయి",

        # Roman Telugu
        "veedhi deepam", "veedhi lights",
        "road meeda light ledu",
        "street light pani cheyyatledu",
        "light velagatledu", "light velagadam ledu",
        "street light off ayyindi",
        "veedhi lo cheekati ga undi",

        # Hindi
        "स्ट्रीट लाइट", "स्ट्रीट लाइट खराब है",
        "सड़क की लाइट", "सड़क पर लाइट नहीं है",
        "बत्ती नहीं जल रही", "लाइट नहीं जल रही",
        "लाइट खराब है", "लाइट बंद है",
        "गली में अंधेरा है", "सड़क पर अंधेरा है",
        "बिजली का खंभा", "स्ट्रीट लाइट काम नहीं कर रही",
        "रोशनी नहीं है", "लाइट ठीक करवानी है"
    ],

    "electricity": [
        # English
        "electricity", "power cut", "power failure",
        "power outage", "current", "current problem",
        "no current", "no electricity", "voltage",
        "low voltage", "high voltage", "transformer",
        "electric pole", "electric wire", "power supply",
        "electric shock", "broken electric wire",
        "electric meter", "meter problem",
        "electricity supply stopped", "power not available",

        # Telugu
        "విద్యుత్", "కరెంట్", "కరెంట్ లేదు",
        "కరెంట్ పోయింది", "విద్యుత్ సమస్య",
        "విద్యుత్ సరఫరా", "కరెంట్ రావడం లేదు",
        "వోల్టేజ్ సమస్య", "తక్కువ వోల్టేజ్",
        "ట్రాన్స్ ఫార్మర్", "ట్రాన్స్ఫార్మర్",
        "విద్యుత్ స్తంభం", "కరెంట్ వైర్",
        "వైర్ తెగిపోయింది", "కరెంట్ షాక్",

        # Roman Telugu
        "current ledu", "current poindi",
        "current poyindi", "current ravatledu",
        "current raavatledu", "karentu ledu",
        "karent poyindi", "power cut ayyindi",
        "voltage problem", "voltage takkuva",
        "transformer problem", "wire tegipoyindi",
        "electricity ledu",

        # Hindi
        "बिजली", "बिजली की समस्या", "बिजली नहीं है",
        "बिजली चली गई", "बिजली कटौती",
        "बिजली की आपूर्ति बंद है", "बिजली नहीं आ रही",
        "बिजली का कनेक्शन", "बिजली का खंभा",
        "बिजली का तार", "तार टूट गया है",
        "करंट", "करंट नहीं आ रहा",
        "वोल्टेज कम है", "कम वोल्टेज",
        "हाई वोल्टेज", "ट्रांसफार्मर खराब है",
        "मीटर खराब है", "बिजली की लाइन खराब है",
        "बिजली बार बार जा रही है"
    ],

    "sanitation": [
        # English
        "public toilet", "toilet", "toilets",
        "restroom", "urinal", "toilet cleaning",
        "dirty toilet", "toilet problem",
        "toilet not clean", "public bathroom",
        "toilet maintenance", "bad smell in toilet",
        "unhygienic toilet", "public hygiene",

        # Telugu
        "మరుగుదొడ్డి", "పబ్లిక్ టాయిలెట్",
        "టాయిలెట్", "టాయిలెట్ సమస్య",
        "టాయిలెట్ శుభ్రంగా లేదు",
        "మరుగుదొడ్డి శుభ్రం చేయాలి",
        "పరిశుభ్రత", "అపరిశుభ్రత",

        # Roman Telugu
        "marugudoddi", "toilet samasya",
        "toilet shubhranga ledu",
        "toilet clean cheyyatledu",
        "public toilet problem",
        "parishubhrata samasya",

        # Hindi
        "सफाई", "स्वच्छता", "गंदगी",
        "सफाई की समस्या", "सफाई नहीं हो रही",
        "सार्वजनिक शौचालय", "शौचालय",
        "शौचालय गंदा है", "शौचालय साफ नहीं है",
        "टॉयलेट", "टॉयलेट की समस्या",
        "शौचालय की सफाई", "शौचालय में बदबू है",
        "सार्वजनिक शौचालय साफ नहीं है",
        "स्वच्छता की कमी"
    ],

    "stray_animals": [
        # English
        "stray dogs", "street dogs", "dog problem",
        "dog bite", "stray animals", "monkeys",
        "monkey problem", "cattle on road",
        "animal problem", "dogs chasing people",
        "dangerous dogs", "animal menace",
        "cow on road", "buffalo on road",

        # Telugu
        "కుక్కలు", "వీధి కుక్కలు",
        "కుక్క కరిచింది", "కుక్కల సమస్య",
        "కోతి", "కోతులు", "కోతి సమస్య",
        "రోడ్డుపై పశువులు", "ఆవులు",
        "వీధి జంతువులు", "కుక్కలు వెంటపడుతున్నాయి",

        # Roman Telugu
        "kukkalu", "veedhi kukkalu",
        "kukka karichindi", "kukkala samasya",
        "kothulu", "kothi samasya",
        "aavulu road meeda unnayi",
        "kukkalu ventapadutunnayi",

        # Hindi
        "आवारा कुत्ते", "सड़क पर कुत्ते",
        "कुत्तों की समस्या", "कुत्ते काट रहे हैं",
        "कुत्ते ने काट लिया", "कुत्ते पीछा कर रहे हैं",
        "बंदर", "बंदरों की समस्या",
        "आवारा पशु", "सड़क पर गाय",
        "सड़क पर भैंस", "जानवरों की समस्या",
        "आवारा जानवर", "खतरनाक कुत्ते",
        "सड़क पर पशु घूम रहे हैं"
    ],

    "traffic": [
        # English
        "traffic", "traffic jam", "traffic signal",
        "signal not working", "road congestion",
        "illegal parking", "wrong parking",
        "parking problem", "traffic problem",
        "vehicle congestion", "no parking",
        "broken traffic signal", "traffic light problem",

        # Telugu
        "ట్రాఫిక్", "ట్రాఫిక్ సమస్య",
        "ట్రాఫిక్ జామ్", "సిగ్నల్ పనిచేయడం లేదు",
        "పార్కింగ్ సమస్య", "తప్పుడు పార్కింగ్",
        "రోడ్డుపై వాహనాలు నిలిపారు",

        # Roman Telugu
        "traffic jam", "traffic samasya",
        "signal pani cheyyatledu",
        "parking samasya", "road meeda traffic",
        "vehicles ekkuvaga unnayi",

        # Hindi
        "ट्रैफिक", "यातायात", "ट्रैफिक जाम",
        "यातायात की समस्या", "सड़क पर जाम",
        "सिग्नल खराब है", "ट्रैफिक सिग्नल काम नहीं कर रहा",
        "लाल बत्ती खराब है", "पार्किंग की समस्या",
        "गलत पार्किंग", "सड़क पर गाड़ियां खड़ी हैं",
        "वाहनों की भीड़", "रास्ता जाम है",
        "ट्रैफिक बहुत ज्यादा है"
    ],

    "noise": [
        # English
        "noise pollution", "loud noise", "loud music",
        "sound pollution", "unwanted noise",
        "loudspeaker", "high volume", "noise problem",
        "sound problem", "disturbing noise",
        "late night noise", "construction noise",

        # Telugu
        "శబ్ద కాలుష్యం", "ఎక్కువ శబ్దం",
        "లౌడ్ స్పీకర్", "గట్టిగా పాటలు",
        "శబ్దం ఎక్కువగా ఉంది", "శబ్ద సమస్య",
        "రాత్రి శబ్దం", "ధ్వని కాలుష్యం",

        # Roman Telugu
        "shabdam ekkuvaga undi",
        "sound ekkuvaga undi",
        "loud music problem",
        "sound pollution", "noise samasya",
        "raatiri sound vastundi",

        # Hindi
        "शोर", "शोर की समस्या", "बहुत शोर है",
        "ध्वनि प्रदूषण", "आवाज बहुत तेज है",
        "तेज आवाज", "लाउडस्पीकर",
        "तेज संगीत", "रात में शोर",
        "रात को तेज आवाज", "निर्माण का शोर",
        "लाउड म्यूजिक", "शोर बंद करवाइए",
        "आसपास बहुत शोर है"
    ],

    "trees": [
        # English
        "fallen tree", "tree fallen", "tree branches",
        "dangerous tree", "tree cutting", "tree removal",
        "tree blocking road", "branches blocking road",
        "broken tree", "tree damaged",
        "tree fell on road", "overgrown branches",

        # Telugu
        "చెట్టు పడిపోయింది", "చెట్టు కొమ్మలు",
        "చెట్టు విరిగిపోయింది", "చెట్టు తొలగించాలి",
        "రోడ్డుపై చెట్టు", "చెట్టు ప్రమాదకరంగా ఉంది",
        "కొమ్మలు రోడ్డుపై ఉన్నాయి",

        # Roman Telugu
        "chettu padipoyindi", "chettu virigindi",
        "chettu kommలు", "chettu tolaginchali",
        "road meeda chettu padindi",
        "chettu kommalu road meeda unnayi",

        # Hindi
        "पेड़ गिर गया", "पेड़ गिर गया है",
        "पेड़ की शाखाएं", "पेड़ की टहनी",
        "पेड़ टूट गया", "पेड़ हटाना है",
        "सड़क पर पेड़ गिर गया",
        "पेड़ सड़क रोक रहा है",
        "खतरनाक पेड़", "पेड़ काटना है",
        "पेड़ की शाखाएं सड़क पर हैं",
        "सूखा पेड़ गिरने वाला है"
    ],

    "public_facilities": [
        # English
        "public park", "park maintenance",
        "playground", "public garden", "bus stop",
        "bus shelter", "broken bench", "public facility",
        "community hall", "park problem",
        "damaged playground", "park not maintained",

        # Telugu
        "పార్క్", "పార్కు సమస్య",
        "బస్ స్టాప్", "బస్టాప్",
        "ఆట స్థలం", "పిల్లల ఆట స్థలం",
        "పార్క్ శుభ్రంగా లేదు",
        "పార్క్ నిర్వహణ",

        # Roman Telugu
        "park samasya", "park clean ledu",
        "bus stop problem", "aata sthalam",
        "playground problem",

        # Hindi
        "पार्क", "पार्क की समस्या",
        "पार्क साफ नहीं है", "पार्क की सफाई",
        "बस स्टॉप", "बस स्टॉप की समस्या",
        "बस शेल्टर", "खेल का मैदान",
        "बच्चों का खेल मैदान", "सार्वजनिक सुविधा",
        "सामुदायिक भवन", "पार्क का रखरखाव",
        "टूटी हुई बेंच", "पार्क की देखभाल नहीं हो रही"
    ],

    "flooding": [
        # English
        "flood", "flooding", "flood water",
        "waterlogging", "rain water accumulation",
        "heavy rain water", "street flooded",
        "road flooded", "water on road",
        "rainwater drainage", "flood problem",

        # Telugu
        "వరద", "వరద నీరు", "రోడ్డుపై నీరు",
        "వర్షపు నీరు", "వర్షపు నీరు నిలిచిపోయింది",
        "నీరు నిలిచిపోయింది", "రోడ్డు మునిగిపోయింది",
        "వర్షం వల్ల నీరు చేరింది",

        # Roman Telugu
        "varada neeru", "road meeda neeru",
        "varshapu neeru", "neeru nilichipoyindi",
        "road munigipoyindi",
        "varsham valla neeru vachindi",

        # Hindi
        "बाढ़", "बाढ़ का पानी", "बारिश का पानी",
        "सड़क पर पानी जमा है", "जलभराव",
        "पानी भर गया है", "बारिश से पानी भर गया",
        "सड़क डूब गई है", "इलाके में बाढ़",
        "बारिश का पानी जमा हो गया",
        "घरों में पानी घुस गया",
        "पानी की निकासी नहीं हो रही",
        "बारिश के कारण जलभराव"
    ],

    "encroachment": [
        # English
        "illegal encroachment", "land encroachment",
        "road encroachment", "footpath encroachment",
        "blocked footpath", "blocked public road",
        "illegal construction", "public land occupied",
        "road occupied", "unauthorized construction",

        # Telugu
        "ఆక్రమణ", "రోడ్డు ఆక్రమణ",
        "ఫుట్ పాత్ ఆక్రమణ", "అక్రమ నిర్మాణం",
        "ప్రభుత్వ స్థలం ఆక్రమణ",
        "రోడ్డును ఆక్రమించారు",

        # Roman Telugu
        "akramana", "road akramana",
        "illegal construction problem",
        "footpath block chesaru",
        "road occupy chesaru",

        # Hindi
        "अतिक्रमण", "सड़क पर कब्जा",
        "फुटपाथ पर कब्जा", "अवैध निर्माण",
        "सरकारी जमीन पर कब्जा",
        "सड़क पर अतिक्रमण", "फुटपाथ पर अतिक्रमण",
        "रास्ता बंद कर दिया है",
        "सार्वजनिक जगह पर कब्जा",
        "अवैध कब्जा", "सड़क घेर ली है",
        "फुटपाथ बंद कर दिया है"
    ]
}


# --------------------------------------------------
# TEXT NORMALIZATION
# --------------------------------------------------

def normalize_text(text):
    value = unicodedata.normalize("NFC", str(text)).lower()
    value = re.sub(r"[^\w\s]", " ", value, flags=re.UNICODE)
    value = re.sub(r"\s+", " ", value).strip()
    return value


def contains_keyword(text, keyword):
    keyword = normalize_text(keyword)

    if not keyword:
        return False

    if any("\u0c00" <= char <= "\u0c7f" for char in keyword):
        return keyword in text

    pattern = r"(?<!\w)" + re.escape(keyword) + r"(?!\w)"
    return re.search(pattern, text, flags=re.UNICODE) is not None


# --------------------------------------------------
# CLASSIFICATION
# --------------------------------------------------

def classify(text):
    value = normalize_text(text)

    if not value:
        return "other"

    scores = {}

    for category, keywords in CATEGORIES.items():
        score = 0

        for keyword in keywords:
            normalized_keyword = normalize_text(keyword)

            if contains_keyword(value, normalized_keyword):
                word_count = len(normalized_keyword.split())
                score += 2 + (word_count * 3)

        if score > 0:
            scores[category] = score

    if not scores:
        return "other"

    return max(scores, key=scores.get)


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# --------------------------------------------------
# ONLINE TEXT TO SPEECH
# --------------------------------------------------

@app.post("/api/speak")
def speak_text():

    data = request.get_json(silent=True) or {}

    speech_text = (data.get("text") or "").strip()
    language = data.get("language", "en-IN")

    if not speech_text:
        return jsonify(error="No text to speak."), 400

    voices = {
        "te-IN": "te-IN-ShrutiNeural",
        "hi-IN": "hi-IN-SwaraNeural",
        "en-IN": "en-IN-NeerjaNeural"
    }

    voice = voices.get(language, "en-IN-NeerjaNeural")

    audio_path = None

    try:
        temp_file = tempfile.NamedTemporaryFile(
            suffix=".mp3",
            delete=False
        )

        audio_path = temp_file.name
        temp_file.close()

        subprocess.run(
            [
                sys.executable,
                "-m",
                "edge_tts",
                "--voice",
                voice,
                "--text",
                speech_text,
                "--write-media",
                audio_path
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=45
        )

        @after_this_request
        def remove_audio(response):
            try:
                if audio_path and os.path.exists(audio_path):
                    os.remove(audio_path)
            except OSError:
                pass
            return response

        return send_file(
            audio_path,
            mimetype="audio/mpeg"
        )

    except subprocess.TimeoutExpired:
        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)

        return jsonify(
            error="Speech generation timed out. Please try again."
        ), 504

    except Exception as error:
        print("TTS ERROR:", repr(error))

        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)

        return jsonify(
            error="Could not generate speech: " + str(error)
        ), 500


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS complaints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ref_id TEXT UNIQUE NOT NULL,
                language TEXT NOT NULL,
                description TEXT NOT NULL,
                category TEXT NOT NULL,
                location TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Received',
                created_at TEXT NOT NULL
            )
        """)


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# --------------------------------------------------
# CLASSIFY COMPLAINT API
# --------------------------------------------------

@app.post("/api/classify")
def classify_api():

    data = request.get_json(silent=True) or {}
    complaint = (data.get("description") or "").strip()

    if not complaint:
        return jsonify(
            error="Please provide a complaint description."
        ), 400

    category = classify(complaint)

    return jsonify(category=category)


# --------------------------------------------------
# REGISTER COMPLAINT API
# --------------------------------------------------

@app.post("/api/complaints")
def create_complaint():

    data = request.get_json(silent=True) or {}

    description = (data.get("description") or "").strip()
    location = (data.get("location") or "").strip()
    language = (data.get("language") or "en-IN").strip()

    if len(description) < 5 or not location:
        return jsonify(
            error="Please provide a complaint and its location."
        ), 400

    category = classify(description)

    ref_id = "CV-" + uuid.uuid4().hex[:8].upper()
    created = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with connect() as conn:
        conn.execute("""
            INSERT INTO complaints
            (ref_id, language, description, category,
             location, status, created_at)
            VALUES (?, ?, ?, ?, ?, 'Received', ?)
        """, (
            ref_id,
            language,
            description,
            category,
            location,
            created
        ))

    return jsonify(
        ref_id=ref_id,
        category=category,
        status="Received",
        message=(
            "Demo complaint saved successfully. "
            "It has not been sent to a government department."
        )
    )


# --------------------------------------------------
# TRACK COMPLAINT API
# --------------------------------------------------

@app.get("/api/complaints/<ref_id>")
def track_complaint(ref_id):

    with connect() as conn:
        row = conn.execute("""
            SELECT ref_id, category, location, status, created_at
            FROM complaints
            WHERE ref_id = ?
        """, (ref_id.upper(),)).fetchone()

    if not row:
        return jsonify(
            error="No complaint was found with that reference number."
        ), 404

    return jsonify(dict(row))


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health():
    return jsonify(status="ok")


# --------------------------------------------------
# START APPLICATION
# --------------------------------------------------

init_db()

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=8000,
        debug=False
    )
