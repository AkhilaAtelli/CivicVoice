
const $ = id => document.getElementById(id);

let currentRef = "";
let activeRecognition = null;
let currentAudio = null;


// --------------------------------------------------
// LANGUAGE DETECTION
// --------------------------------------------------

function detectLanguage(text) {

  if (/[\u0C00-\u0C7F]/.test(text)) return "te-IN";

  if (/[\u0900-\u097F]/.test(text)) return "hi-IN";

  const romanTelugu =
    /\b(ma|maa|inti|dhaggara|daggara|undhi|undi|ledu|leedu|ravatledu|raavatledu|samasy[a]?|avuthundi|avutundi|chesaru|cheyyali|lo|ki|nundi|veedhi|neellu|neeru|ikkada|akkada)\b/i;

  if (romanTelugu.test(text)) return "te-IN";

  const romanHindi =
    /\b(mera|meri|mere|paani|pani|samasya|nahi|nahin|hai|hamare|gali|sadak|kachra|bijli)\b/i;

  if (romanHindi.test(text)) return "hi-IN";

  return "en-IN";
}


// --------------------------------------------------
// ONLINE TEXT TO SPEECH
// --------------------------------------------------

async function say(text, language = "en-IN") {

  try {

    if (currentAudio) {
      currentAudio.pause();

      if (currentAudio.src.startsWith("blob:")) {
        URL.revokeObjectURL(currentAudio.src);
      }

      currentAudio = null;
    }

    const response = await fetch("/api/speak", {

      method: "POST",

      headers: {
        "Content-Type": "application/json"
      },

      body: JSON.stringify({
        text: text,
        language: language
      })

    });

    if (!response.ok) {
      throw new Error("Speech generation failed.");
    }

    const audioBlob = await response.blob();

    const audioURL = URL.createObjectURL(audioBlob);

    currentAudio = new Audio(audioURL);

    currentAudio.onended = () => {
      URL.revokeObjectURL(audioURL);
      currentAudio = null;
    };

    await currentAudio.play();

  } catch (error) {

    console.error("Speech error:", error);

    alert(
      "Unable to play voice. Please check your internet connection."
    );
  }
}


// Stop online speech
function stopSpeech() {

  if (currentAudio) {

    currentAudio.pause();

    if (currentAudio.src.startsWith("blob:")) {
      URL.revokeObjectURL(currentAudio.src);
    }

    currentAudio = null;
  }
}


// --------------------------------------------------
// SPEECH RECOGNITION
// --------------------------------------------------

function makeRecognition(target, isLocation = false) {

  const SR =
    window.SpeechRecognition ||
    window.webkitSpeechRecognition;

  const status = isLocation
    ? $("locationStatus")
    : $("micStatus");

  const button = isLocation
    ? $("locationMic")
    : $("micBtn");

  if (!SR) {

    status.textContent =
      "Voice recognition is unavailable. Please use Chrome.";

    return;
  }

  if (activeRecognition) {

    try {
      activeRecognition.stop();
    } catch (error) {}

    activeRecognition = null;
  }

  const recognition = new SR();

  activeRecognition = recognition;

  recognition.lang =
    $("language").value || "en-IN";

  recognition.interimResults = true;

  recognition.continuous = false;

  recognition.maxAlternatives = 1;

  let finalText = "";

  let recognitionError = "";

  target.value = "";

  status.textContent = "Starting microphone...";

  recognition.onstart = () => {

    status.textContent =
      "Listening... Speak now.";

    button.classList.add("listening");
  };


  recognition.onresult = event => {

    let interimText = "";

    for (
      let i = event.resultIndex;
      i < event.results.length;
      i++
    ) {

      const transcript =
        event.results[i][0].transcript;

      if (event.results[i].isFinal) {

        finalText += transcript + " ";

      } else {

        interimText += transcript;
      }
    }

    target.value =
      (finalText + interimText).trim();
  };


  recognition.onerror = event => {

    recognitionError = event.error;

    const errors = {

      "not-allowed":
        "Microphone permission denied. Allow microphone access in Chrome.",

      "service-not-allowed":
        "Speech recognition service is blocked.",

      "no-speech":
        "No speech detected. Please try again.",

      "audio-capture":
        "Microphone not found. Check your microphone connection.",

      "network":
        "Speech recognition network error. Check your internet connection.",

      "aborted":
        "Recording interrupted. Please try again."
    };

    status.textContent =
      errors[event.error] ||
      "Microphone error: " + event.error;
  };


  recognition.onend = () => {

    button.classList.remove("listening");

    if (activeRecognition === recognition) {
      activeRecognition = null;
    }

    if (recognitionError) {
      return;
    }

    if (target.value.trim()) {

      status.textContent = isLocation
        ? "Location captured. Please review it."
        : "Speech captured. Please review the text.";

      if (!isLocation) {
        identify();
      }

    } else {

      status.textContent =
        "No speech captured. Please try again or type instead.";
    }
  };


  try {

    recognition.start();

  } catch (error) {

    activeRecognition = null;

    button.classList.remove("listening");

    status.textContent =
      "Could not start microphone. Please try again.";

    console.error("Recognition start error:", error);
  }
}


// --------------------------------------------------
// COMPLAINT MICROPHONE
// --------------------------------------------------

if ($("micBtn")) {

  $("micBtn").addEventListener("click", () => {

    makeRecognition(
      $("description"),
      false
    );

  });
}


// --------------------------------------------------
// LOCATION MICROPHONE
// --------------------------------------------------

if ($("locationMic")) {

  $("locationMic").addEventListener("click", () => {

    makeRecognition(
      $("location"),
      true
    );

  });
}


// --------------------------------------------------
// CATEGORY DETECTION
// --------------------------------------------------

async function identify() {

  const description =
    $("description").value.trim();

  if (!description) {

    $("category").value = "";

    return;
  }

  try {

    const res = await fetch("/api/classify", {

      method: "POST",

      headers: {
        "Content-Type": "application/json"
      },

      body: JSON.stringify({
        description: description
      })

    });

    const data = await res.json();

    if (!res.ok) {
      throw new Error(
        data.error || "Classification failed."
      );
    }

    $("category").value =
      (data.category || "other")
        .replace(/_/g, " ")
        .replace(/\b\w/g, c => c.toUpperCase());

  } catch (error) {

    console.error(error);

    $("category").value =
      "Could not identify";
  }
}


if ($("detectBtn")) {
  $("detectBtn").onclick = identify;
}

if ($("description")) {
  $("description").addEventListener("blur", identify);
}


// --------------------------------------------------
// TRANSLATED CATEGORY NAMES
// --------------------------------------------------

const categoryNames = {

  "te-IN": {
    water: "నీటి సమస్య",
    garbage: "చెత్త సమస్య",
    roads: "రోడ్ల సమస్య",
    drainage: "డ్రైనేజ్ సమస్య",
    streetlights: "వీధి దీపాల సమస్య",
    electricity: "విద్యుత్ సమస్య",
    sanitation: "పరిశుభ్రత సమస్య",
    stray_animals: "వీధి జంతువుల సమస్య",
    traffic: "ట్రాఫిక్ సమస్య",
    noise: "శబ్ద కాలుష్య సమస్య",
    trees: "చెట్ల సమస్య",
    public_facilities: "ప్రజా సౌకర్యాల సమస్య",
    flooding: "వరద సమస్య",
    encroachment: "ఆక్రమణ సమస్య",
    other: "ఇతర సమస్య"
  },

  "hi-IN": {
    water: "पानी की समस्या",
    garbage: "कचरे की समस्या",
    roads: "सड़क की समस्या",
    drainage: "नाली की समस्या",
    streetlights: "स्ट्रीट लाइट की समस्या",
    electricity: "बिजली की समस्या",
    sanitation: "स्वच्छता की समस्या",
    stray_animals: "आवारा जानवरों की समस्या",
    traffic: "यातायात की समस्या",
    noise: "शोर की समस्या",
    trees: "पेड़ों की समस्या",
    public_facilities: "सार्वजनिक सुविधाओं की समस्या",
    flooding: "बाढ़ की समस्या",
    encroachment: "अतिक्रमण की समस्या",
    other: "अन्य समस्या"
  }
};


// --------------------------------------------------
// SPEAK COMPLAINT REVIEW
// --------------------------------------------------

function speakComplaintReview(
  description,
  category,
  location
) {

  const detectedLanguage =
    detectLanguage(description);

  const categoryKey =
    category.toLowerCase().replace(/ /g, "_");

  const translatedCategory =
    categoryNames[detectedLanguage]?.[categoryKey]
    || category;

  let message = "";

  if (detectedLanguage === "te-IN") {

    message =
      "మీ ఫిర్యాదును మరోసారి చదువుతాను. " +
      "మీరు చెప్పిన సమస్య: " +
      description + ". " +
      "గుర్తించిన సమస్య: " +
      translatedCategory + ". " +
      "సమస్య ఉన్న ప్రదేశం: " +
      location + ". " +
      "ఈ వివరాలన్నీ సరైనవేనా? " +
      "ఫిర్యాదును నమోదు చేయడానికి కన్ఫర్మ్ బటన్ నొక్కండి. " +
      "మార్పులు చేయడానికి బ్యాక్ బటన్ నొక్కండి.";

  } else if (detectedLanguage === "hi-IN") {

    message =
      "मैं आपकी शिकायत दोबारा पढ़ता हूँ। " +
      "आपकी शिकायत: " +
      description + ". " +
      "पहचानी गई समस्या: " +
      translatedCategory + ". " +
      "समस्या का स्थान: " +
      location + ". " +
      "क्या ये सभी जानकारी सही हैं? " +
      "शिकायत दर्ज करने के लिए कन्फर्म बटन दबाएँ। " +
      "बदलाव करने के लिए बैक बटन दबाएँ.";

  } else {

    message =
      "Let me read your complaint. " +
      "Your complaint is: " +
      description + ". " +
      "Detected issue: " +
      translatedCategory + ". " +
      "Location: " +
      location + ". " +
      "Are all these details correct? " +
      "Press Confirm to register your complaint, " +
      "or press Back to make changes.";
  }

  say(message, detectedLanguage);
}


// --------------------------------------------------
// REVIEW COMPLAINT
// --------------------------------------------------

if ($("reviewBtn")) {

  $("reviewBtn").onclick = async () => {

    const description =
      $("description").value.trim();

    const location =
      $("location").value.trim();

    if (description.length < 5) {

      alert(
        "Please describe the issue in a little more detail."
      );

      return;
    }

    if (!location) {

      alert(
        "Please tell us the area, street or landmark."
      );

      $("location").focus();

      return;
    }

    await identify();

    const category =
      $("category").value || "Other";

    $("reviewDescription").textContent =
      description;

    $("reviewCategory").textContent =
      category;

    $("reviewLocation").textContent =
      location;

    $("reportPanel").classList.add("hidden");

    $("reviewPanel").classList.remove("hidden");

    speakComplaintReview(
      description,
      category,
      location
    );
  };
}


// --------------------------------------------------
// BACK TO EDIT
// --------------------------------------------------

if ($("backBtn")) {

  $("backBtn").onclick = () => {

    stopSpeech();

    $("reviewPanel").classList.add("hidden");

    $("reportPanel").classList.remove("hidden");
  };
}


// --------------------------------------------------
// REGISTER COMPLAINT
// --------------------------------------------------

if ($("submitBtn")) {

  $("submitBtn").onclick = async () => {

    $("submitBtn").disabled = true;

    $("submitBtn").textContent = "Saving...";

    try {

      const description =
        $("description").value.trim();

      const detectedLanguage =
        detectLanguage(description);

      const res = await fetch("/api/complaints", {

        method: "POST",

        headers: {
          "Content-Type": "application/json"
        },

        body: JSON.stringify({

          description: description,

          location: $("location").value.trim(),

          language: detectedLanguage

        })

      });

      const data = await res.json();

      if (!res.ok) {

        throw new Error(
          data.error || "Could not save complaint."
        );
      }

      currentRef = data.ref_id;

      $("reference").textContent =
        currentRef;

      $("reviewPanel").classList.add("hidden");

      $("successPanel").classList.remove("hidden");

      let successMessage = "";

      if (detectedLanguage === "te-IN") {

        successMessage =
          "మీ ఫిర్యాదు విజయవంతంగా సేవ్ చేయబడింది. " +
          "మీ రిఫరెన్స్ నంబర్ " +
          currentRef.split("").join(" ") + ".";

      } else if (detectedLanguage === "hi-IN") {

        successMessage =
          "आपकी शिकायत सफलतापूर्वक सेव हो गई है। " +
          "आपका रेफरेंस नंबर " +
          currentRef.split("").join(" ") + ".";

      } else {

        successMessage =
          "Your demo complaint has been saved. " +
          "Your reference number is " +
          currentRef.split("").join(" ");
      }

      say(successMessage, detectedLanguage);

    } catch (error) {

      alert(error.message);

    } finally {

      $("submitBtn").disabled = false;

      $("submitBtn").textContent =
        "Confirm & register";
    }
  };
}


// --------------------------------------------------
// TRACK THIS COMPLAINT
// --------------------------------------------------

if ($("trackThisBtn")) {

  $("trackThisBtn").onclick = () => {

    $("trackId").value = currentRef;

    $("trackBtn").click();

    $("trackId").scrollIntoView({

      behavior: "smooth",

      block: "center"
    });
  };
}


// --------------------------------------------------
// TRACK COMPLAINT
// --------------------------------------------------

if ($("trackBtn")) {

  $("trackBtn").onclick = async () => {

    const id =
      $("trackId").value.trim();

    if (!id) {

      $("trackResult").textContent =
        "Enter a reference number first.";

      return;
    }

    $("trackResult").textContent =
      "Looking up your complaint...";

    try {

      const res = await fetch(
        "/api/complaints/" +
        encodeURIComponent(id)
      );

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.error);
      }

      $("trackResult").textContent =
        "Reference: " + data.ref_id +
        " | Category: " + data.category +
        " | Location: " + data.location +
        " | Status: " + data.status +
        " | Created: " + data.created_at;

      const detectedLanguage =
        detectLanguage($("description").value);

      let trackingMessage = "";

      if (detectedLanguage === "te-IN") {

        trackingMessage =
          "మీ ఫిర్యాదు స్థితి " +
          data.status + ".";

      } else if (detectedLanguage === "hi-IN") {

        trackingMessage =
          "आपकी शिकायत की स्थिति " +
          data.status + " है।";

      } else {

        trackingMessage =
          "Your complaint status is " +
          data.status;
      }

      say(trackingMessage, detectedLanguage);

    } catch (error) {

      $("trackResult").textContent =
        error.message;
    }
  };
}
