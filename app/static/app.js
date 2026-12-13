const form = document.querySelector("#profile");
const results = document.querySelector("#results");
const languageSelect = document.querySelector("#lang");
const occupationSelect = document.querySelector("#occupation");
const farmerExtra = document.querySelector("#farmer-extra");
let currentLanguage = localStorage.getItem("jansethu-language") || "en";
let lastPayload = null;

const translations = {
  en: {
    brandTag:"PUBLIC BENEFITS, MADE CLEAR",navHow:"How it works",navDiscover:"Discover schemes",findSchemes:"Find schemes",
    heroEyebrow:"A CLEARER WAY TO ACCESS PUBLIC SUPPORT",heroTitleA:"Benefits you deserve.",heroTitleB:"Clarity you can trust.",
    heroDescription:"Discover government schemes that may fit your circumstances. Understand why you match, what information is missing, and where to apply — all in one place.",
    findMySchemes:"Find my schemes",seeHow:"See how it works ↓",trustAccount:"✓ No account needed",trustExplain:"✓ Explainable matches",trustSources:"✓ Official sources",
    passportLabel:"JANSETHU / ELIGIBILITY PASSPORT",livePreview:"● LIVE PREVIEW",passportTitleA:"Your profile.",passportTitleB:"Your possibilities.",
    profileCompleteness:"PROFILE COMPLETENESS",educationRequirement:"Education requirement",matchedProfile:"Matched with your profile",matched:"Matched",stateResidency:"State residency",incomeCondition:"Income condition",confirmDetail:"One detail needs confirmation",review:"Review",previewDisclaimer:"Illustrative preview — not an official eligibility decision.",
    builtAroundPeople:"BUILT AROUND PEOPLE",centralSchemes:"Central schemes",transparentCriteria:"Transparent criteria",journeyEyebrow:"A SIMPLE, HUMAN JOURNEY",journeyTitleA:"From searching to",journeyTitleB:"knowing your next step.",
    journeyDescription:"No complicated government terminology. Just clear information, one step at a time.",stepOne:"01 / TELL US",stepOneTitle:"Share the basics",stepOneDescription:"Answer a few optional questions about your state, education and circumstances.",
    stepTwo:"02 / DISCOVER",stepTwoTitle:"See relevant schemes",stepTwoDescription:"Transparent rules compare your answers with the criteria available in our catalogue.",stepThree:"03 / TAKE ACTION",stepThreeTitle:"Know what comes next",stepThreeDescription:"Review missing details, documents, guidance and official application sources.",
    discoverEyebrow:"PERSONALISED SCHEME DISCOVERY",discoverTitleA:"Let's find your",discoverTitleB:"next opportunity.",profilePrivacy:"Your profile is used for this request only. This prototype does not save it.",
    yourProfile:"YOUR PROFILE",stepAboutYou:"STEP 01 — ABOUT YOU",ageLabel:"Age",agePlaceholder:"e.g. 19",stateLabel:"State / UT *",chooseState:"Choose your state",occupationLabel:"Current occupation *",chooseOccupation:"Choose occupation",
    student:"Student",farmer:"Farmer",employed:"Employed",selfEmployed:"Self-employed",unemployed:"Not employed",seniorCitizen:"Senior citizen",educationLabel:"Education level",chooseEducation:"Choose education",school:"School",undergraduate:"Undergraduate",postgraduate:"Postgraduate",diploma:"Diploma",other:"Other",
    landLabel:"Does your farmer family own cultivable land recorded in land records?",notSure:"Not sure / Prefer to verify",yes:"Yes",no:"No",discoverButton:"Discover relevant schemes",privacyNote:"Your answers are processed to generate this result and are not saved by this demo.",
    emptyTitle:"Your discovery starts here.",emptyDescription:"Complete your state and occupation to see relevant scheme opportunities. Unrelated schemes will be filtered out.",
    closingEyebrow:"INFORMATION SHOULD EMPOWER EVERYONE",closingTitleA:"Less confusion.",closingTitleB:"More possibility.",startDiscovering:"Start discovering",
    footerDisclaimer:"Independent information prototype. Not affiliated with any government department.",
    checking:"Checking schemes relevant to your profile…",resultsTitle:"Possible schemes for your profile",resultsIntro:"These schemes match your selected occupation and state. Review every condition on the official website before applying.",
    completeProfile:"Choose your state and occupation first to discover relevant schemes.",noCatalogue:"There are currently no catalogue entries for this occupation and state. Student schemes and unrelated categories have been filtered out.",
    noPotential:"No possible matches were found from the information provided. You can review your answers or check the official scheme catalogue.",
    potentialMatch:"Potential match",needsInformation:"More information needed",manualReview:"Manual verification required",notMatched:"Does not match",
    officialSource:"Official source ↗",viewDetails:"View checks and next steps",documents:"Documents to review",applicationGuidance:"Application guidance",
    statusMatched:"Matched",statusNotMatched:"Not matched",statusUnknown:"Needs information",summaryPotential:"All configured checks match. Verify the full official notification and exclusions.",
    summaryNeeds:"Some required profile information is missing.",summaryReview:"Detailed eligibility rules need manual verification on the official source.",
    errorTitle:"We couldn't complete the search.",errorMessage:"Please check your connection and try again.",noLand:"No",farmerLandHint:"This question appears because PM-KISAN requires landholding verification. Other exclusion rules also apply.",
    fieldOccupation:"Applicant occupation",fieldState:"State residency",fieldCultivableLand:"Cultivable land in official records",emptyResultsTitle:"No relevant schemes found",allIndia:"All India",stateKarnataka:"Karnataka",stateMaharashtra:"Maharashtra",stateHimachal:"Himachal Pradesh",stateTamilNadu:"Tamil Nadu",stateKerala:"Kerala",stateTelangana:"Telangana",stateAndhra:"Andhra Pradesh",stateDelhi:"Delhi",stateOther:"Other",categoryEducation:"Education",categoryAgriculture:"Agriculture"
  },
  kn: {
    brandTag:"ಸರ್ಕಾರಿ ಸೌಲಭ್ಯಗಳು — ಸ್ಪಷ್ಟವಾಗಿ",navHow:"ಇದು ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ",navDiscover:"ಯೋಜನೆಗಳನ್ನು ಹುಡುಕಿ",findSchemes:"ಯೋಜನೆಗಳನ್ನು ಹುಡುಕಿ",
    heroEyebrow:"ಸರ್ಕಾರಿ ಸೌಲಭ್ಯಗಳನ್ನು ಸುಲಭವಾಗಿ ಪಡೆಯುವ ಮಾರ್ಗ",heroTitleA:"ನಿಮಗೆ ಸಲ್ಲುವ ಸೌಲಭ್ಯಗಳು.",heroTitleB:"ನಂಬಬಹುದಾದ ಸ್ಪಷ್ಟತೆ.",
    heroDescription:"ನಿಮ್ಮ ಪರಿಸ್ಥಿತಿಗೆ ಹೊಂದುವ ಸರ್ಕಾರಿ ಯೋಜನೆಗಳನ್ನು ಕಂಡುಹಿಡಿಯಿರಿ. ನೀವು ಏಕೆ ಹೊಂದಿಕೆಯಾಗುತ್ತೀರಿ, ಯಾವ ಮಾಹಿತಿ ಬೇಕಾಗಿದೆ ಮತ್ತು ಎಲ್ಲಿ ಅರ್ಜಿ ಸಲ್ಲಿಸಬೇಕು ಎಂಬುದನ್ನು ಒಂದೇ ಸ್ಥಳದಲ್ಲಿ ತಿಳಿಯಿರಿ.",
    findMySchemes:"ನನ್ನ ಯೋಜನೆಗಳನ್ನು ಹುಡುಕಿ",seeHow:"ಇದು ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ ↓",trustAccount:"✓ ಖಾತೆ ಅಗತ್ಯವಿಲ್ಲ",trustExplain:"✓ ಹೊಂದಾಣಿಕೆಯ ಸ್ಪಷ್ಟ ವಿವರಣೆ",trustSources:"✓ ಅಧಿಕೃತ ಮೂಲಗಳು",
    passportLabel:"ಜನಸೇತು / ಅರ್ಹತಾ ವಿವರ",livePreview:"● ನೇರ ಪೂರ್ವವೀಕ್ಷಣೆ",passportTitleA:"ನಿಮ್ಮ ಪ್ರೊಫೈಲ್.",passportTitleB:"ನಿಮ್ಮ ಅವಕಾಶಗಳು.",
    profileCompleteness:"ಪ್ರೊಫೈಲ್ ಪೂರ್ಣತೆ",educationRequirement:"ಶಿಕ್ಷಣದ ಅರ್ಹತೆ",matchedProfile:"ನಿಮ್ಮ ಪ್ರೊಫೈಲ್‌ಗೆ ಹೊಂದಿದೆ",matched:"ಹೊಂದಿದೆ",stateResidency:"ರಾಜ್ಯದ ನಿವಾಸ",incomeCondition:"ಆದಾಯದ ಷರತ್ತು",confirmDetail:"ಒಂದು ವಿವರವನ್ನು ದೃಢೀಕರಿಸಬೇಕು",review:"ಪರಿಶೀಲಿಸಿ",previewDisclaimer:"ಇದು ಉದಾಹರಣೆಯ ಪೂರ್ವವೀಕ್ಷಣೆ ಮಾತ್ರ — ಅಧಿಕೃತ ಅರ್ಹತಾ ನಿರ್ಧಾರವಲ್ಲ.",
    builtAroundPeople:"ಜನರಿಗಾಗಿ ನಿರ್ಮಿಸಲಾಗಿದೆ",centralSchemes:"ಕೇಂದ್ರ ಸರ್ಕಾರದ ಯೋಜನೆಗಳು",transparentCriteria:"ಪಾರದರ್ಶಕ ಮಾನದಂಡಗಳು",journeyEyebrow:"ಸರಳವಾದ, ಜನಸ್ನೇಹಿ ಪ್ರಕ್ರಿಯೆ",journeyTitleA:"ಹುಡುಕುವುದರಿಂದ",journeyTitleB:"ಮುಂದಿನ ಹೆಜ್ಜೆ ತಿಳಿಯುವವರೆಗೆ.",
    journeyDescription:"ಕಷ್ಟವಾದ ಸರ್ಕಾರಿ ಪದಗಳಿಲ್ಲ. ಹಂತ ಹಂತವಾಗಿ ಸ್ಪಷ್ಟ ಮಾಹಿತಿ ಮಾತ್ರ.",stepOne:"01 / ತಿಳಿಸಿ",stepOneTitle:"ಮೂಲ ವಿವರಗಳನ್ನು ನೀಡಿ",stepOneDescription:"ನಿಮ್ಮ ರಾಜ್ಯ, ಶಿಕ್ಷಣ ಮತ್ತು ಪರಿಸ್ಥಿತಿಯ ಕುರಿತು ಕೆಲವು ಪ್ರಶ್ನೆಗಳಿಗೆ ಉತ್ತರಿಸಿ.",
    stepTwo:"02 / ಕಂಡುಹಿಡಿಯಿರಿ",stepTwoTitle:"ಸಂಬಂಧಿತ ಯೋಜನೆಗಳನ್ನು ನೋಡಿ",stepTwoDescription:"ನಿಮ್ಮ ಉತ್ತರಗಳನ್ನು ನಮ್ಮ ಪಟ್ಟಿಯಲ್ಲಿರುವ ಮಾನದಂಡಗಳೊಂದಿಗೆ ಪಾರದರ್ಶಕವಾಗಿ ಹೋಲಿಸಲಾಗುತ್ತದೆ.",stepThree:"03 / ಮುಂದುವರಿಯಿರಿ",stepThreeTitle:"ಮುಂದೇನು ಮಾಡಬೇಕೆಂದು ತಿಳಿಯಿರಿ",stepThreeDescription:"ಬಾಕಿ ವಿವರಗಳು, ದಾಖಲೆಗಳು, ಮಾರ್ಗದರ್ಶನ ಮತ್ತು ಅಧಿಕೃತ ಅರ್ಜಿ ಮೂಲಗಳನ್ನು ಪರಿಶೀಲಿಸಿ.",
    discoverEyebrow:"ನಿಮಗೆ ಹೊಂದುವ ಯೋಜನೆಗಳ ಹುಡುಕಾಟ",discoverTitleA:"ನಿಮ್ಮ ಮುಂದಿನ",discoverTitleB:"ಅವಕಾಶವನ್ನು ಹುಡುಕೋಣ.",profilePrivacy:"ನಿಮ್ಮ ಪ್ರೊಫೈಲ್ ಈ ವಿನಂತಿಗೆ ಮಾತ್ರ ಬಳಕೆಯಾಗುತ್ತದೆ. ಈ ಮಾದರಿ ಅದನ್ನು ಉಳಿಸುವುದಿಲ್ಲ.",
    yourProfile:"ನಿಮ್ಮ ಪ್ರೊಫೈಲ್",stepAboutYou:"ಹಂತ 01 — ನಿಮ್ಮ ಬಗ್ಗೆ",ageLabel:"ವಯಸ್ಸು",agePlaceholder:"ಉದಾ. 19",stateLabel:"ರಾಜ್ಯ / ಕೇಂದ್ರಾಡಳಿತ ಪ್ರದೇಶ *",chooseState:"ನಿಮ್ಮ ರಾಜ್ಯ ಆಯ್ಕೆಮಾಡಿ",occupationLabel:"ಪ್ರಸ್ತುತ ಉದ್ಯೋಗ *",chooseOccupation:"ಉದ್ಯೋಗ ಆಯ್ಕೆಮಾಡಿ",
    student:"ವಿದ್ಯಾರ್ಥಿ",farmer:"ರೈತ",employed:"ಉದ್ಯೋಗಿ",selfEmployed:"ಸ್ವಯಂ ಉದ್ಯೋಗಿ",unemployed:"ಉದ್ಯೋಗದಲ್ಲಿಲ್ಲ",seniorCitizen:"ಹಿರಿಯ ನಾಗರಿಕ",educationLabel:"ಶಿಕ್ಷಣದ ಮಟ್ಟ",chooseEducation:"ಶಿಕ್ಷಣ ಆಯ್ಕೆಮಾಡಿ",school:"ಶಾಲೆ",undergraduate:"ಪದವಿ",postgraduate:"ಸ್ನಾತಕೋತ್ತರ",diploma:"ಡಿಪ್ಲೊಮಾ",other:"ಇತರೆ",
    landLabel:"ನಿಮ್ಮ ರೈತ ಕುಟುಂಬದ ಹೆಸರಿನಲ್ಲಿ ಭೂ ದಾಖಲೆಗಳಲ್ಲಿ ಕೃಷಿಯೋಗ್ಯ ಭೂಮಿ ಇದೆಯೇ?",notSure:"ಖಚಿತವಿಲ್ಲ / ಪರಿಶೀಲಿಸಬೇಕು",yes:"ಹೌದು",no:"ಇಲ್ಲ",discoverButton:"ಸಂಬಂಧಿತ ಯೋಜನೆಗಳನ್ನು ಹುಡುಕಿ",privacyNote:"ಫಲಿತಾಂಶ ತಯಾರಿಸಲು ನಿಮ್ಮ ಉತ್ತರಗಳನ್ನು ಬಳಸಲಾಗುತ್ತದೆ; ಈ ಡೆಮೊ ಅವುಗಳನ್ನು ಉಳಿಸುವುದಿಲ್ಲ.",
    emptyTitle:"ನಿಮ್ಮ ಹುಡುಕಾಟ ಇಲ್ಲಿಂದ ಪ್ರಾರಂಭವಾಗುತ್ತದೆ.",emptyDescription:"ಸಂಬಂಧಿತ ಯೋಜನೆಗಳನ್ನು ನೋಡಲು ನಿಮ್ಮ ರಾಜ್ಯ ಮತ್ತು ಉದ್ಯೋಗವನ್ನು ಆಯ್ಕೆಮಾಡಿ. ಸಂಬಂಧವಿಲ್ಲದ ಯೋಜನೆಗಳನ್ನು ಪಟ್ಟಿಯಿಂದ ತೆಗೆದುಹಾಕಲಾಗುತ್ತದೆ.",
    closingEyebrow:"ಮಾಹಿತಿ ಎಲ್ಲರಿಗೂ ಶಕ್ತಿ ನೀಡಬೇಕು",closingTitleA:"ಕಡಿಮೆ ಗೊಂದಲ.",closingTitleB:"ಹೆಚ್ಚಿನ ಅವಕಾಶ.",startDiscovering:"ಹುಡುಕಾಟ ಪ್ರಾರಂಭಿಸಿ",
    footerDisclaimer:"ಸ್ವತಂತ್ರ ಮಾಹಿತಿ ಮಾದರಿ. ಯಾವುದೇ ಸರ್ಕಾರಿ ಇಲಾಖೆಯೊಂದಿಗೆ ಸಂಬಂಧ ಹೊಂದಿಲ್ಲ.",
    checking:"ನಿಮ್ಮ ಪ್ರೊಫೈಲ್‌ಗೆ ಹೊಂದುವ ಯೋಜನೆಗಳನ್ನು ಪರಿಶೀಲಿಸಲಾಗುತ್ತಿದೆ…",resultsTitle:"ನಿಮ್ಮ ಪ್ರೊಫೈಲ್‌ಗೆ ಹೊಂದುವ ಸಾಧ್ಯತೆಯಿರುವ ಯೋಜನೆಗಳು",resultsIntro:"ನಿಮ್ಮ ಉದ್ಯೋಗ ಮತ್ತು ರಾಜ್ಯಕ್ಕೆ ಹೊಂದುವ ಯೋಜನೆಗಳು ಇವು. ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ಮೊದಲು ಅಧಿಕೃತ ವೆಬ್‌ಸೈಟ್‌ನಲ್ಲಿ ಎಲ್ಲಾ ಷರತ್ತುಗಳನ್ನು ಪರಿಶೀಲಿಸಿ.",
    completeProfile:"ಸಂಬಂಧಿತ ಯೋಜನೆಗಳನ್ನು ಹುಡುಕಲು ಮೊದಲು ರಾಜ್ಯ ಮತ್ತು ಉದ್ಯೋಗವನ್ನು ಆಯ್ಕೆಮಾಡಿ.",noCatalogue:"ಈ ಉದ್ಯೋಗ ಮತ್ತು ರಾಜ್ಯಕ್ಕೆ ಪ್ರಸ್ತುತ ಪಟ್ಟಿಯಲ್ಲಿ ಯೋಜನೆಗಳಿಲ್ಲ. ವಿದ್ಯಾರ್ಥಿ ಯೋಜನೆಗಳು ಮತ್ತು ಸಂಬಂಧವಿಲ್ಲದ ವರ್ಗಗಳನ್ನು ತೆಗೆದುಹಾಕಲಾಗಿದೆ.",
    noPotential:"ನೀಡಿದ ಮಾಹಿತಿಯ ಆಧಾರದ ಮೇಲೆ ಹೊಂದುವ ಸಾಧ್ಯತೆಯಿರುವ ಯೋಜನೆಗಳು ಕಂಡುಬಂದಿಲ್ಲ. ನಿಮ್ಮ ಉತ್ತರಗಳನ್ನು ಪರಿಶೀಲಿಸಿ ಅಥವಾ ಅಧಿಕೃತ ಯೋಜನಾ ಪಟ್ಟಿಯನ್ನು ನೋಡಿ.",
    potentialMatch:"ಹೊಂದುವ ಸಾಧ್ಯತೆ ಇದೆ",needsInformation:"ಹೆಚ್ಚಿನ ಮಾಹಿತಿ ಅಗತ್ಯ",manualReview:"ಕೈಯಾರೆ ಪರಿಶೀಲನೆ ಅಗತ್ಯ",notMatched:"ಹೊಂದಿಕೆಯಾಗುವುದಿಲ್ಲ",
    officialSource:"ಅಧಿಕೃತ ಮೂಲ ↗",viewDetails:"ಪರಿಶೀಲನೆಗಳು ಮತ್ತು ಮುಂದಿನ ಹಂತಗಳು",documents:"ಪರಿಶೀಲಿಸಬೇಕಾದ ದಾಖಲೆಗಳು",applicationGuidance:"ಅರ್ಜಿ ಮಾರ್ಗದರ್ಶನ",
    statusMatched:"ಹೊಂದಿದೆ",statusNotMatched:"ಹೊಂದಿಲ್ಲ",statusUnknown:"ಮಾಹಿತಿ ಅಗತ್ಯ",summaryPotential:"ಈಗಾಗಲೇ ಹೊಂದಿಸಿದ ಎಲ್ಲಾ ಮಾನದಂಡಗಳು ಹೊಂದಿವೆ. ಸಂಪೂರ್ಣ ಅಧಿಕೃತ ಅಧಿಸೂಚನೆ ಮತ್ತು ಹೊರತಾಗಿಸುವ ಷರತ್ತುಗಳನ್ನು ಪರಿಶೀಲಿಸಿ.",
    summaryNeeds:"ಕೆಲವು ಅಗತ್ಯ ವಿವರಗಳು ಲಭ್ಯವಿಲ್ಲ.",summaryReview:"ಅರ್ಹತಾ ನಿಯಮಗಳನ್ನು ಅಧಿಕೃತ ಮೂಲದಲ್ಲಿ ಕೈಯಾರೆ ಪರಿಶೀಲಿಸಬೇಕು.",
    errorTitle:"ಹುಡುಕಾಟ ಪೂರ್ಣಗೊಳಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ.",errorMessage:"ನಿಮ್ಮ ಸಂಪರ್ಕವನ್ನು ಪರಿಶೀಲಿಸಿ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",noLand:"ಇಲ್ಲ",farmerLandHint:"PM-KISANಗೆ ಭೂಹಿಡುವಳಿ ಪರಿಶೀಲನೆ ಅಗತ್ಯವಿರುವುದರಿಂದ ಈ ಪ್ರಶ್ನೆ ಕಾಣಿಸುತ್ತದೆ. ಇತರ ಹೊರತಾಗಿಸುವ ಷರತ್ತುಗಳೂ ಅನ್ವಯಿಸುತ್ತವೆ.",
    fieldOccupation:"ಅರ್ಜಿದಾರರ ಉದ್ಯೋಗ",fieldState:"ರಾಜ್ಯದ ನಿವಾಸ",fieldCultivableLand:"ಅಧಿಕೃತ ದಾಖಲೆಗಳಲ್ಲಿರುವ ಕೃಷಿಯೋಗ್ಯ ಭೂಮಿ",emptyResultsTitle:"ಸಂಬಂಧಿತ ಯೋಜನೆಗಳು ಕಂಡುಬಂದಿಲ್ಲ",categoryEducation:"ಶಿಕ್ಷಣ",categoryAgriculture:"ಕೃಷಿ",allIndia:"ಭಾರತದಾದ್ಯಂತ",stateKarnataka:"ಕರ್ನಾಟಕ",stateMaharashtra:"ಮಹಾರಾಷ್ಟ್ರ",stateHimachal:"ಹಿಮಾಚಲ ಪ್ರದೇಶ",stateTamilNadu:"ತಮಿಳುನಾಡು",stateKerala:"ಕೇರಳ",stateTelangana:"ತೆಲಂಗಾಣ",stateAndhra:"ಆಂಧ್ರ ಪ್ರದೇಶ",stateDelhi:"ದೆಹಲಿ",stateOther:"ಇತರೆ"
  },
  hi: {
    brandTag:"सरकारी लाभ — स्पष्ट जानकारी",navHow:"यह कैसे काम करता है",navDiscover:"योजनाएँ खोजें",findSchemes:"योजनाएँ खोजें",
    heroEyebrow:"सरकारी सहायता तक पहुँचने का आसान तरीका",heroTitleA:"आपके हक़ के लाभ.",heroTitleB:"भरोसेमंद स्पष्टता.",
    heroDescription:"अपनी परिस्थितियों के अनुरूप सरकारी योजनाएँ खोजें। जानें कि आपका प्रोफ़ाइल क्यों मेल खाता है, कौन-सी जानकारी बाकी है और आवेदन कहाँ करना है — सब एक ही जगह।",
    findMySchemes:"मेरी योजनाएँ खोजें",seeHow:"यह कैसे काम करता है ↓",trustAccount:"✓ खाता आवश्यक नहीं",trustExplain:"✓ समझने योग्य मिलान",trustSources:"✓ आधिकारिक स्रोत",
    passportLabel:"जनसेतु / पात्रता विवरण",livePreview:"● लाइव पूर्वावलोकन",passportTitleA:"आपका प्रोफ़ाइल.",passportTitleB:"आपके अवसर.",
    profileCompleteness:"प्रोफ़ाइल पूर्णता",educationRequirement:"शिक्षा की शर्त",matchedProfile:"आपके प्रोफ़ाइल से मेल खाता है",matched:"मेल खाता है",stateResidency:"राज्य निवास",incomeCondition:"आय की शर्त",confirmDetail:"एक जानकारी की पुष्टि आवश्यक है",review:"जाँचें",previewDisclaimer:"यह केवल उदाहरण है — आधिकारिक पात्रता निर्णय नहीं।",
    builtAroundPeople:"लोगों को ध्यान में रखकर बनाया गया",centralSchemes:"केंद्र सरकार की योजनाएँ",transparentCriteria:"पारदर्शी मानदंड",journeyEyebrow:"सरल और नागरिक-केंद्रित प्रक्रिया",journeyTitleA:"खोज से लेकर",journeyTitleB:"अगला कदम समझने तक।",
    journeyDescription:"जटिल सरकारी शब्द नहीं। हर कदम पर स्पष्ट जानकारी।",stepOne:"01 / बताइए",stepOneTitle:"बुनियादी जानकारी दें",stepOneDescription:"अपने राज्य, शिक्षा और परिस्थितियों से जुड़े कुछ सवालों के जवाब दें।",
    stepTwo:"02 / खोजें",stepTwoTitle:"संबंधित योजनाएँ देखें",stepTwoDescription:"आपके जवाबों की तुलना सूची में उपलब्ध मानदंडों से स्पष्ट रूप से की जाएगी।",stepThree:"03 / आगे बढ़ें",stepThreeTitle:"अगला कदम जानें",stepThreeDescription:"बाकी जानकारी, दस्तावेज़, मार्गदर्शन और आधिकारिक आवेदन स्रोत देखें।",
    discoverEyebrow:"आपके लिए योजनाओं की खोज",discoverTitleA:"आइए आपका",discoverTitleB:"अगला अवसर खोजें।",profilePrivacy:"आपकी प्रोफ़ाइल केवल इस अनुरोध के लिए उपयोग होती है। यह प्रोटोटाइप इसे सहेजता नहीं है।",
    yourProfile:"आपकी प्रोफ़ाइल",stepAboutYou:"चरण 01 — आपके बारे में",ageLabel:"आयु",agePlaceholder:"जैसे 19",stateLabel:"राज्य / केंद्रशासित प्रदेश *",chooseState:"अपना राज्य चुनें",occupationLabel:"वर्तमान व्यवसाय *",chooseOccupation:"व्यवसाय चुनें",
    student:"विद्यार्थी",farmer:"किसान",employed:"नौकरीपेशा",selfEmployed:"स्वरोज़गार",unemployed:"रोज़गार में नहीं",seniorCitizen:"वरिष्ठ नागरिक",educationLabel:"शिक्षा का स्तर",chooseEducation:"शिक्षा चुनें",school:"स्कूल",undergraduate:"स्नातक",postgraduate:"स्नातकोत्तर",diploma:"डिप्लोमा",other:"अन्य",
    landLabel:"क्या आपके किसान परिवार के नाम पर भूमि रिकॉर्ड में खेती योग्य ज़मीन दर्ज है?",notSure:"निश्चित नहीं / जाँच करनी है",yes:"हाँ",no:"नहीं",discoverButton:"संबंधित योजनाएँ खोजें",privacyNote:"आपके जवाब परिणाम बनाने के लिए उपयोग होते हैं; यह डेमो उन्हें सहेजता नहीं है।",
    emptyTitle:"आपकी खोज यहाँ से शुरू होती है।",emptyDescription:"संबंधित योजनाएँ देखने के लिए अपना राज्य और व्यवसाय चुनें। असंबंधित योजनाएँ परिणामों से हटा दी जाएँगी।",
    closingEyebrow:"जानकारी हर किसी को सक्षम बनाए",closingTitleA:"कम उलझन.",closingTitleB:"ज़्यादा अवसर.",startDiscovering:"खोज शुरू करें",
    footerDisclaimer:"स्वतंत्र सूचना प्रोटोटाइप। किसी सरकारी विभाग से संबद्ध नहीं।",
    checking:"आपकी प्रोफ़ाइल से संबंधित योजनाएँ जाँची जा रही हैं…",resultsTitle:"आपकी प्रोफ़ाइल के लिए संभावित योजनाएँ",resultsIntro:"ये योजनाएँ आपके चुने हुए व्यवसाय और राज्य से मेल खाती हैं। आवेदन से पहले आधिकारिक वेबसाइट पर सभी शर्तें जाँचें।",
    completeProfile:"संबंधित योजनाएँ खोजने के लिए पहले अपना राज्य और व्यवसाय चुनें।",noCatalogue:"इस व्यवसाय और राज्य के लिए अभी सूची में कोई योजना नहीं है। विद्यार्थी योजनाएँ और असंबंधित श्रेणियाँ हटा दी गई हैं।",
    noPotential:"दी गई जानकारी के आधार पर कोई संभावित मिलान नहीं मिला। अपने जवाब जाँचें या आधिकारिक योजना सूची देखें।",
    potentialMatch:"संभावित मिलान",needsInformation:"अधिक जानकारी आवश्यक",manualReview:"मैन्युअल सत्यापन आवश्यक",notMatched:"मेल नहीं खाता",
    officialSource:"आधिकारिक स्रोत ↗",viewDetails:"जाँच और अगले कदम देखें",documents:"जाँचने योग्य दस्तावेज़",applicationGuidance:"आवेदन मार्गदर्शन",
    statusMatched:"मेल खाता है",statusNotMatched:"मेल नहीं खाता",statusUnknown:"जानकारी आवश्यक",summaryPotential:"सभी दर्ज मानदंड मेल खाते हैं। पूरी आधिकारिक अधिसूचना और अपवर्जन शर्तें जाँचें।",
    summaryNeeds:"कुछ आवश्यक जानकारी उपलब्ध नहीं है।",summaryReview:"पात्रता नियमों का आधिकारिक स्रोत पर मैन्युअल सत्यापन आवश्यक है।",
    errorTitle:"खोज पूरी नहीं हो सकी।",errorMessage:"कृपया अपना इंटरनेट कनेक्शन जाँचकर फिर प्रयास करें।",noLand:"नहीं",farmerLandHint:"PM-KISAN के लिए भूमि-धारिता सत्यापन आवश्यक है, इसलिए यह प्रश्न दिखता है। अन्य अपवर्जन शर्तें भी लागू होती हैं।",
    fieldOccupation:"आवेदक का व्यवसाय",fieldState:"राज्य निवास",fieldCultivableLand:"आधिकारिक रिकॉर्ड में खेती योग्य भूमि",emptyResultsTitle:"कोई संबंधित योजना नहीं मिली",categoryEducation:"शिक्षा",categoryAgriculture:"कृषि",allIndia:"पूरे भारत में",stateKarnataka:"कर्नाटक",stateMaharashtra:"महाराष्ट्र",stateHimachal:"हिमाचल प्रदेश",stateTamilNadu:"तमिलनाडु",stateKerala:"केरल",stateTelangana:"तेलंगाना",stateAndhra:"आंध्र प्रदेश",stateDelhi:"दिल्ली",stateOther:"अन्य"
  }
};

function t(key) {
  return (translations[currentLanguage] && translations[currentLanguage][key]) || translations.en[key] || key;
}
function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, ch => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));
}
function applyLanguage(lang) {
  currentLanguage = translations[lang] ? lang : "en";
  localStorage.setItem("jansethu-language", currentLanguage);
  languageSelect.value = currentLanguage;
  document.documentElement.lang = currentLanguage;
  document.querySelectorAll("[data-i18n]").forEach(el => {
    const value = t(el.dataset.i18n);
    if (value) el.textContent = value;
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach(el => {
    el.placeholder = t(el.dataset.i18nPlaceholder);
  });
  document.title = currentLanguage === "kn" ? "ಜನಸೇತು — ನಿಮಗೆ ಹೊಂದುವ ಸೌಲಭ್ಯಗಳನ್ನು ಹುಡುಕಿ" :
    currentLanguage === "hi" ? "जनसेतु — अपने लिए उपयुक्त सहायता खोजें" :
    "JanSethu — Find the support meant for you";
  if (lastPayload) renderResults(lastPayload);
}
const stateKeys = {"All India":"allIndia","Karnataka":"stateKarnataka","Maharashtra":"stateMaharashtra","Himachal Pradesh":"stateHimachal","Tamil Nadu":"stateTamilNadu","Kerala":"stateKerala","Telangana":"stateTelangana","Andhra Pradesh":"stateAndhra","Delhi":"stateDelhi","Other":"stateOther"};
function localizedState(state) { return stateKeys[state] ? t(stateKeys[state]) : state; }
function localizedCategory(category) {
  if (category === "Education") return t("categoryEducation");
  if (category === "Agriculture") return t("categoryAgriculture");
  return category;
}
function localizedScheme(scheme, field) {
  const local = scheme.translations && scheme.translations[currentLanguage];
  return local && local[field] ? local[field] : scheme[field];
}
function renderResults(payload) {
  if (!payload.results || payload.results.length === 0) {
    const message = payload.message_key === "complete_profile" ? t("completeProfile") :
      payload.message_key === "no_catalogue" ? t("noCatalogue") : t("noPotential");
    results.innerHTML = "<div class='empty-icon'>✳</div><h3>" + escapeHtml(t("emptyResultsTitle")) + "</h3><p>" + escapeHtml(message) + "</p>";
    return;
  }
  const cards = payload.results.map(item => {
    const s = item.scheme, e = item.eligibility;
    const statusKey = e.status === "potential_match" ? "potentialMatch" : e.status === "needs_information" ? "needsInformation" : "manualReview";
    const summaryKey = e.status === "potential_match" ? "summaryPotential" : e.status === "needs_information" ? "summaryNeeds" : "summaryReview";
    const checks = (e.checks || []).map(check => {
      const labelKey = check.field === "occupation" ? "fieldOccupation" : check.field === "state" ? "fieldState" : check.field === "cultivable_land" ? "fieldCultivableLand" : null;
      const status = check.status === "matched" ? t("statusMatched") : check.status === "not_matched" ? t("statusNotMatched") : t("statusUnknown");
      return "<li>" + escapeHtml(labelKey ? t(labelKey) : check.label) + ": " + escapeHtml(status) + "</li>";
    }).join("");
    const documents = (localizedScheme(s,"documents") || []).map(value => "<li>" + escapeHtml(value) + "</li>").join("");
    const steps = (localizedScheme(s,"steps") || []).map(value => "<li>" + escapeHtml(value) + "</li>").join("");
    const name = localizedScheme(s,"name") || s.name;
    const description = localizedScheme(s,"description") || s.description;
    const verification = localizedScheme(s,"verification") || s.verification;
    const benefits = localizedScheme(s,"benefits") || s.benefits;
    return "<article class='result-card'><span class='pill " + (e.status !== "potential_match" ? "warn" : "") + "'>" + escapeHtml(t(statusKey)) + "</span><h4>" + escapeHtml(name) + "</h4><p>" + escapeHtml(localizedState(s.state)) + " · " + escapeHtml(localizedCategory(s.category)) + "</p><p>" + escapeHtml(description || "") + "</p><p><b>" + escapeHtml(benefits || "") + "</b></p><p class='verification-note'>" + escapeHtml(verification || "") + "</p><a class='source' target='_blank' rel='noopener' href='" + escapeHtml(s.source) + "'>" + escapeHtml(t("officialSource")) + "</a><details><summary>" + escapeHtml(t("viewDetails")) + "</summary><ul>" + checks + "</ul><p><b>" + escapeHtml(t("documents")) + "</b></p><ul>" + documents + "</ul><p><b>" + escapeHtml(t("applicationGuidance")) + "</b></p><ol>" + steps + "</ol></details></article>";
  }).join("");
  results.innerHTML = "<div class='eyebrow'>" + escapeHtml(t("resultsTitle")) + "</div><h3>" + escapeHtml(t("resultsTitle")) + "</h3><p>" + escapeHtml(t("resultsIntro")) + "</p>" + cards;
}

document.querySelector("#theme").addEventListener("click", () => {
  document.body.classList.toggle("dark");
  localStorage.setItem("jansethu-theme", document.body.classList.contains("dark") ? "dark" : "light");
});
if (localStorage.getItem("jansethu-theme") === "dark") document.body.classList.add("dark");
languageSelect.addEventListener("change", event => applyLanguage(event.target.value));
occupationSelect.addEventListener("change", () => {
  const isFarmer = occupationSelect.value === "farmer";
  farmerExtra.hidden = !isFarmer;
  if (!isFarmer) document.querySelector("#cultivable-land").value = "";
});
form.addEventListener("submit", async event => {
  event.preventDefault();
  if (!form.reportValidity()) return;
  const data = Object.fromEntries(new FormData(form));
  if (data.age === "") delete data.age; else if (data.age !== undefined) data.age = Number(data.age);
  Object.keys(data).forEach(key => { if (data[key] === "") delete data[key]; });
  results.innerHTML = "<p>" + escapeHtml(t("checking")) + "</p>";
  try {
    const response = await fetch("/api/match", {
      method:"POST",
      headers:{"Content-Type":"application/json"},
      body:JSON.stringify({profile:data})
    });
    if (!response.ok) throw new Error("Request failed");
    lastPayload = await response.json();
    renderResults(lastPayload);
  } catch (error) {
    results.innerHTML = "<h3>" + escapeHtml(t("errorTitle")) + "</h3><p>" + escapeHtml(t("errorMessage")) + "</p>";
  }
});
applyLanguage(currentLanguage);
farmerExtra.hidden = occupationSelect.value !== "farmer";
