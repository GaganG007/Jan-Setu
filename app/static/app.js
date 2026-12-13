const form = document.querySelector("#profile");
const results = document.querySelector("#results");
const languageSelect = document.querySelector("#lang");
const occupationSelect = document.querySelector("#occupation");
const farmerExtra = { hidden: true };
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

Object.assign(translations.en, {"additionalQuestions":"A FEW MORE DETAILS","enterValue":"Enter a value","emptyResultsTitle":"Your discovery starts here.","officialApplication":"Official application","eligibilityChecks":"Eligibility checks","readinessError":"Could not load the readiness checklist. Please retry.","noCatalogue":"No schemes in the current catalogue match this occupation and state.","noPotential":"No possible matches were found from the information provided."});
Object.assign(translations.kn, {"additionalQuestions":"ಇನ್ನಷ್ಟು ಕೆಲವು ವಿವರಗಳು","enterValue":"ಮೌಲ್ಯ ನಮೂದಿಸಿ","emptyResultsTitle":"ನಿಮ್ಮ ಹುಡುಕಾಟ ಇಲ್ಲಿಂದ ಪ್ರಾರಂಭವಾಗುತ್ತದೆ.","officialApplication":"ಅಧಿಕೃತ ಅರ್ಜಿ","eligibilityChecks":"ಅರ್ಹತಾ ಪರಿಶೀಲನೆಗಳು","readinessError":"ಅರ್ಜಿ ಸಿದ್ಧತಾ ಪಟ್ಟಿಯನ್ನು ಲೋಡ್ ಮಾಡಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.","noCatalogue":"ಈ ಉದ್ಯೋಗ ಮತ್ತು ರಾಜ್ಯಕ್ಕೆ ಪ್ರಸ್ತುತ ಪಟ್ಟಿಯಲ್ಲಿ ಯೋಜನೆಗಳು ಕಂಡುಬಂದಿಲ್ಲ.","noPotential":"ನೀಡಿದ ಮಾಹಿತಿಯ ಆಧಾರದ ಮೇಲೆ ಹೊಂದುವ ಸಾಧ್ಯತೆಯಿರುವ ಯೋಜನೆಗಳು ಕಂಡುಬಂದಿಲ್ಲ."});
Object.assign(translations.hi, {"additionalQuestions":"कुछ और जानकारी","enterValue":"मान दर्ज करें","emptyResultsTitle":"आपकी खोज यहाँ से शुरू होती है।","officialApplication":"आधिकारिक आवेदन","eligibilityChecks":"पात्रता जाँच","readinessError":"आवेदन तैयारी सूची लोड नहीं हो सकी। कृपया फिर प्रयास करें।","noCatalogue":"इस व्यवसाय और राज्य के लिए वर्तमान सूची में कोई योजना नहीं मिली।","noPotential":"दी गई जानकारी के आधार पर कोई संभावित मिलान नहीं मिला।"});

// JanSethu 2.0 interactive profile, eligibility passport and readiness layer.
const dynamicFields = document.querySelector("#dynamic-fields");
const readinessDialog = document.querySelector("#readiness-dialog");
const readinessContent = document.querySelector("#readiness-content");
const booleanFields = new Set([
  "class12_top_percentile","regular_course","diploma_course","post_class12_gap","other_scholarship",
  "course_after_class12","full_time_course","institution_notified","admission_via_cap",
  "landholding_farmer_family","institutional_landholder","income_tax_payer","constitutional_post_holder",
  "government_employee_excluded","professional_practice_excluded","crop_in_notified_list","area_notified",
  "insurable_interest","cultivation_document_available","agricultural_activity","cultivable_land_verified",
  "new_enterprise","prior_government_subsidy","education_class8","street_vendor","certificate_of_vending",
  "ulb_survey_identified","rural_resident","poor_household_identified","special_group","indian_national",
  "job_role_eligible","unemployed","establishment_covered","establishment_covered_esic","disability",
  "bpl_household","age_related_disability","senior_income_eligible","other_pension","covered_by_epfo_esic_nps"
]);
const numberFields = new Set([
  "annual_family_income","monthly_income","family_beneficiaries","previous_semester_attendance",
  "education_gap_years","project_cost","monthly_wages"
]);
const profileQuestionSets = {
  student: [
    ["social_category","qSocialCategory","select",[["SC","SC"],["ST","ST"],["OBC","OBC"],["EBC","EBC"],["EWS","EWS"],["General","General"]]],
    ["economic_category","qEconomicCategory","select",[["EBC","EBC"],["EWS","EWS"],["General","General"]]],
    ["annual_family_income","qAnnualIncome","number"],
    ["class12_top_percentile","qTopPercentile","boolean"],
    ["regular_course","qRegularCourse","boolean"],
    ["diploma_course","qDiplomaCourse","boolean"],
    ["post_class12_gap","qPostClass12Gap","boolean"],
    ["other_scholarship","qOtherScholarship","boolean"],
    ["course_after_class12","qCourseAfter12","boolean"],
    ["full_time_course","qFullTimeCourse","boolean"],
    ["institution_notified","qNotifiedInstitution","boolean"],
    ["admission_via_cap","qAdmissionCAP","boolean"],
    ["family_beneficiaries","qFamilyBeneficiaries","number"],
    ["previous_semester_attendance","qAttendance","number"],
    ["education_gap_years","qEducationGap","number"],
    ["institution_type","qInstitutionType","select",[["government","Government"],["aided","Aided"],["private","Private"],["deemed_university","Deemed university"],["self_financed","Self-financed"]]]
  ],
  farmer: [
    ["landholding_farmer_family","qLandholding","boolean"],
    ["institutional_landholder","qInstitutionalLand","boolean"],
    ["income_tax_payer","qTaxPayer","boolean"],
    ["constitutional_post_holder","qConstitutionalPost","boolean"],
    ["government_employee_excluded","qGovEmployee","boolean"],
    ["professional_practice_excluded","qProfessional","boolean"],
    ["crop_in_notified_list","qNotifiedCrop","boolean"],
    ["area_notified","qNotifiedArea","boolean"],
    ["insurable_interest","qInsurableInterest","boolean"],
    ["cultivation_document_available","qCultivationProof","boolean"],
    ["farmer_type","qFarmerType","select",[["owner_cultivator","Owner cultivator"],["tenant_farmer","Tenant farmer"],["oral_lessee","Oral lessee"],["sharecropper","Sharecropper"],["farmer_jlg","Farmer JLG"]]],
    ["agricultural_activity","qAgriculturalActivity","boolean"],
    ["cultivable_land_verified","qVerifiedLand","boolean"]
  ],
  self_employed: [
    ["new_enterprise","qNewEnterprise","boolean"],
    ["prior_government_subsidy","qPriorSubsidy","boolean"],
    ["project_type","qProjectType","select",[["manufacturing","Manufacturing"],["service","Service / business"]]],
    ["project_cost","qProjectCost","number"],
    ["education_class8","qClass8","boolean"],
    ["street_vendor","qStreetVendor","boolean"],
    ["certificate_of_vending","qVendorCertificate","boolean"],
    ["ulb_survey_identified","qULBSurvey","boolean"],
    ["monthly_income","qMonthlyIncome","number"],
    ["covered_by_epfo_esic_nps","qCoveredBySocialSecurity","boolean"]
  ],
  unemployed: [
    ["unemployed","qCurrentlyUnemployed","boolean"],
    ["rural_resident","qRuralResident","boolean"],
    ["poor_household_identified","qPoorHousehold","boolean"],
    ["special_group","qSpecialGroup","boolean"],
    ["indian_national","qIndianNational","boolean"],
    ["job_role_eligible","qJobRoleEligible","boolean"]
  ],
  employed: [
    ["establishment_covered","qEPFCovered","boolean"],
    ["monthly_wages","qMonthlyWages","number"],
    ["establishment_covered_esic","qESICCovered","boolean"],
    ["disability","qDisability","boolean"]
  ],
  senior_citizen: [
    ["bpl_household","qBPL","boolean"],
    ["age_related_disability","qAgeRelatedDisability","boolean"],
    ["senior_income_eligible","qSeniorIncome","boolean"],
    ["other_pension","qOtherPension","boolean"],
    ["occupational_group","qSeniorOccupation","select",[["small_farmer","Small farmer"],["marginal_farmer","Marginal farmer"],["agricultural_labourer","Agricultural labourer"],["weaver","Weaver"],["unorganised_worker","Unorganised worker"]]]
  ]
};

Object.assign(translations.en, {
  navAssistant:"Ask JanSethu", adminPortal:"Scheme verification admin",
  assistantEyebrow:"VOICE-FIRST MULTILINGUAL HELP",assistantTitle:"Ask JanSethu in your language.",
  assistantDescription:"Ask about scheme eligibility, documents or next steps. Voice input is optional; you can always type.",
  assistantPlaceholder:"Ask about a scheme…",askButton:"Ask",speakButton:"Speak",assistantEmpty:"Your answer and official sources will appear here.",
  readAnswer:"Read answer aloud",checkingAssistant:"Checking the official scheme catalogue…",
  readinessTitle:"Application readiness",prepareApplication:"Prepare application",close:"Close",
  resultsCount:"relevant scheme records",filteredOut:"Unrelated categories and states were filtered out.",
  qSocialCategory:"Social category",qEconomicCategory:"Economic category",qAnnualIncome:"Annual family income (₹)",
  qTopPercentile:"Did you score above the 80th percentile in the relevant Class XII board/stream?",
  qRegularCourse:"Are you enrolled in a regular (not distance/correspondence) course?",
  qDiplomaCourse:"Is this a diploma course?",qPostClass12Gap:"Did you take a disqualifying gap after Class XII?",
  qOtherScholarship:"Are you receiving another scholarship or fee reimbursement?",
  qCourseAfter12:"Is your course beyond Class XII?",qFullTimeCourse:"Is this a full-time course?",
  qNotifiedInstitution:"Is your institution on the official notified list?",qAdmissionCAP:"Was admission through the Centralized Admission Process (CAP)?",
  qFamilyBeneficiaries:"Number of family members receiving this scheme this academic year",qAttendance:"Previous semester attendance (%)",
  qEducationGap:"Study gap during the course (years)",qInstitutionType:"Institution type",
  qLandholding:"Does the farmer family hold cultivable land in official records?",qInstitutionalLand:"Is the land held by an institution?",
  qTaxPayer:"Is any farmer-family member an income-tax payer?",qConstitutionalPost:"Is a farmer-family member a current/former constitutional office holder?",
  qGovEmployee:"Is a farmer-family member in an excluded government service/retired category?",
  qProfessional:"Is a farmer-family member a registered professional in active practice?",
  qNotifiedCrop:"Is the crop notified for your season?",qNotifiedArea:"Is your farm location in a notified area?",
  qInsurableInterest:"Do you have insurable interest in this crop?",qCultivationProof:"Do you have accepted land/tenancy/cultivation proof?",
  qFarmerType:"Farmer category",qAgriculturalActivity:"Do you undertake crop cultivation or eligible allied activity?",
  qVerifiedLand:"Is your cultivable land verified in the State land-record system?",
  qNewEnterprise:"Is this a new enterprise/project?",qPriorSubsidy:"Have you/this unit already received a similar government subsidy?",
  qProjectType:"Project type",qProjectCost:"Proposed project cost (₹)",qClass8:"Have you passed at least Class VIII?",
  qStreetVendor:"Are you a street vendor?",qVendorCertificate:"Do you have a Certificate of Vending / vendor ID?",
  qULBSurvey:"Are you included in the Urban Local Body vendor identification survey?",
  qMonthlyIncome:"Monthly income (₹)",qCoveredBySocialSecurity:"Are you covered by EPFO, ESIC or NPS?",
  qCurrentlyUnemployed:"Are you currently unemployed and seeking work?",qRuralResident:"Do you live in a rural area?",
  qPoorHousehold:"Has your household been identified as eligible under the rural-poor process?",
  qSpecialGroup:"Do you belong to a DDU-GKY special group with a notified age relaxation?",
  qIndianNational:"Are you an Indian national?",qJobRoleEligible:"Do you meet the selected course/job-role conditions?",
  qEPFCovered:"Is your employer/establishment covered under EPF?",qMonthlyWages:"Monthly wages (₹)",
  qESICCovered:"Is your establishment and work location covered by ESI?",qDisability:"Do you have a notified disability?",
  qBPL:"Are you listed in an eligible BPL household?",qAgeRelatedDisability:"Do you have an age-related disability/infirmity?",
  qSeniorIncome:"Do you meet the current RVY income/BPL condition?",qOtherPension:"Are you receiving another pension?",
  qSeniorOccupation:"Occupational group",yes:"Yes",no:"No",chooseAnswer:"Choose an answer",chooseValue:"Choose",
  statusVerified:"Source-verified record",statusManual:"Manual verification required",
  matchExplanation:"Eligibility explanation",officialNotification:"Official notification / source",
  noRelevant:"No relevant scheme records were found for this state and occupation.",
  notAnOfficialDecision:"A potential match is not an approval or official eligibility decision.",
  readinessNotice:"Preparation guidance only. Confirm current official requirements before applying."
});
Object.assign(translations.kn, {
  navAssistant:"ಜನಸೇತುವನ್ನು ಕೇಳಿ", adminPortal:"ಯೋಜನೆ ಪರಿಶೀಲನೆ ನಿರ್ವಾಹಕ",
  assistantEyebrow:"ಧ್ವನಿ ಆಧಾರಿತ ಬಹುಭಾಷಾ ಸಹಾಯ",assistantTitle:"ನಿಮ್ಮ ಭಾಷೆಯಲ್ಲಿ ಜನಸೇತುವನ್ನು ಕೇಳಿ.",
  assistantDescription:"ಅರ್ಹತೆ, ದಾಖಲೆಗಳು ಅಥವಾ ಮುಂದಿನ ಹಂತಗಳ ಬಗ್ಗೆ ಕೇಳಿ. ಧ್ವನಿ ಐಚ್ಛಿಕ; ನೀವು ಟೈಪ್ ಕೂಡ ಮಾಡಬಹುದು.",
  assistantPlaceholder:"ಯೋಜನೆಯ ಬಗ್ಗೆ ಕೇಳಿ…",askButton:"ಕೇಳಿ",speakButton:"ಮಾತನಾಡಿ",assistantEmpty:"ನಿಮ್ಮ ಉತ್ತರ ಮತ್ತು ಅಧಿಕೃತ ಮೂಲಗಳು ಇಲ್ಲಿ ಕಾಣಿಸುತ್ತವೆ.",
  readAnswer:"ಉತ್ತರವನ್ನು ಧ್ವನಿಯಾಗಿ ಕೇಳಿ",checkingAssistant:"ಅಧಿಕೃತ ಯೋಜನಾ ಪಟ್ಟಿಯನ್ನು ಪರಿಶೀಲಿಸಲಾಗುತ್ತಿದೆ…",
  readinessTitle:"ಅರ್ಜಿ ಸಿದ್ಧತೆ",prepareApplication:"ಅರ್ಜಿಗೆ ಸಿದ್ಧರಾಗಿ",close:"ಮುಚ್ಚಿ",
  resultsCount:"ಸಂಬಂಧಿತ ಯೋಜನಾ ದಾಖಲೆಗಳು",filteredOut:"ಸಂಬಂಧವಿಲ್ಲದ ಉದ್ಯೋಗ ವರ್ಗಗಳು ಮತ್ತು ರಾಜ್ಯಗಳನ್ನು ತೆಗೆದುಹಾಕಲಾಗಿದೆ.",
  qSocialCategory:"ಸಾಮಾಜಿಕ ವರ್ಗ",qEconomicCategory:"ಆರ್ಥಿಕ ವರ್ಗ",qAnnualIncome:"ವಾರ್ಷಿಕ ಕುಟುಂಬ ಆದಾಯ (₹)",
  qTopPercentile:"ಸಂಬಂಧಿತ 12ನೇ ತರಗತಿ ಮಂಡಳಿ/ವಿಭಾಗದಲ್ಲಿ 80ನೇ ಪರ್ಸೆಂಟೈಲ್‌ಗಿಂತ ಹೆಚ್ಚು ಅಂಕ ಪಡೆದಿದ್ದೀರಾ?",
  qRegularCourse:"ನಿಯಮಿತ ಕೋರ್ಸ್‌ನಲ್ಲಿ (ದೂರ ಶಿಕ್ಷಣವಲ್ಲ) ಓದುತ್ತಿದ್ದೀರಾ?",qDiplomaCourse:"ಇದು ಡಿಪ್ಲೊಮಾ ಕೋರ್ಸ್ ಆಗಿದೆಯೇ?",
  qPostClass12Gap:"12ನೇ ತರಗತಿಯ ನಂತರ ಅನರ್ಹಗೊಳಿಸುವ ಅಧ್ಯಯನ ವಿರಾಮವಿತ್ತೇ?",qOtherScholarship:"ಬೇರೆ ವಿದ್ಯಾರ್ಥಿವೇತನ ಅಥವಾ ಶುಲ್ಕ ಮರುಪಾವತಿ ಪಡೆಯುತ್ತಿದ್ದೀರಾ?",
  qCourseAfter12:"ನಿಮ್ಮ ಕೋರ್ಸ್ 12ನೇ ತರಗತಿಯ ನಂತರದದ್ದೇ?",qFullTimeCourse:"ಇದು ಪೂರ್ಣಕಾಲಿಕ ಕೋರ್ಸ್ ಆಗಿದೆಯೇ?",
  qNotifiedInstitution:"ನಿಮ್ಮ ಸಂಸ್ಥೆ ಅಧಿಕೃತ ಅಧಿಸೂಚಿತ ಪಟ್ಟಿಯಲ್ಲಿದೆಯೇ?",qAdmissionCAP:"CAP ಮೂಲಕ ಪ್ರವೇಶ ಪಡೆದಿದ್ದೀರಾ?",
  qFamilyBeneficiaries:"ಈ ಶೈಕ್ಷಣಿಕ ವರ್ಷದಲ್ಲಿ ಈ ಯೋಜನೆ ಪಡೆಯುತ್ತಿರುವ ಕುಟುಂಬ ಸದಸ್ಯರ ಸಂಖ್ಯೆ",qAttendance:"ಹಿಂದಿನ ಸೆಮಿಸ್ಟರ್ ಹಾಜರಾತಿ (%)",
  qEducationGap:"ಕೋರ್ಸ್ ಅವಧಿಯಲ್ಲಿನ ಅಧ್ಯಯನ ವಿರಾಮ (ವರ್ಷ)",qInstitutionType:"ಸಂಸ್ಥೆಯ ಪ್ರಕಾರ",
  qLandholding:"ರೈತ ಕುಟುಂಬದ ಕೃಷಿಯೋಗ್ಯ ಭೂಮಿ ಅಧಿಕೃತ ದಾಖಲೆಗಳಲ್ಲಿದೆಯೇ?",qInstitutionalLand:"ಭೂಮಿ ಸಂಸ್ಥೆಯ ಹೆಸರಿನಲ್ಲಿದೆಯೇ?",
  qTaxPayer:"ರೈತ ಕುಟುಂಬದ ಯಾರಾದರೂ ಆದಾಯ ತೆರಿಗೆ ಪಾವತಿದಾರರೇ?",qConstitutionalPost:"ಕುಟುಂಬದ ಯಾರಾದರೂ ಪ್ರಸ್ತುತ/ಮಾಜಿ ಸಾಂವಿಧಾನಿಕ ಹುದ್ದೆಯಲ್ಲಿದ್ದಾರೆಯೇ?",
  qGovEmployee:"ಕುಟುಂಬದ ಯಾರಾದರೂ ಹೊರತಾಗಿಸುವ ಸರ್ಕಾರಿ ಸೇವೆ/ನಿವೃತ್ತ ವರ್ಗದಲ್ಲಿದ್ದಾರೆಯೇ?",qProfessional:"ಕುಟುಂಬದ ಯಾರಾದರೂ ನೋಂದಾಯಿತ ವೃತ್ತಿಪರರು ಸಕ್ರಿಯವಾಗಿ ವೃತ್ತಿ ನಡೆಸುತ್ತಾರೆಯೇ?",
  qNotifiedCrop:"ನಿಮ್ಮ ಬೆಳೆ ಈ ಹಂಗಾಮಿಗೆ ಅಧಿಸೂಚಿತವಾಗಿದೆಯೇ?",qNotifiedArea:"ನಿಮ್ಮ ಕೃಷಿಭೂಮಿ ಅಧಿಸೂಚಿತ ಪ್ರದೇಶದಲ್ಲಿದೆಯೇ?",
  qInsurableInterest:"ಈ ಬೆಳೆಯಲ್ಲಿ ನಿಮಗೆ ವಿಮೆ ಮಾಡಬಹುದಾದ ಹಿತಾಸಕ್ತಿಯಿದೆಯೇ?",qCultivationProof:"ಸ್ವೀಕರಿಸಲ್ಪಡುವ ಭೂಮಿ/ಬಾಡಿಗೆ/ಕೃಷಿ ದಾಖಲೆ ಇದೆಯೇ?",
  qFarmerType:"ರೈತರ ವರ್ಗ",qAgriculturalActivity:"ಬೆಳೆ ಕೃಷಿ ಅಥವಾ ಅರ್ಹ ಸಂಬಂಧಿತ ಚಟುವಟಿಕೆ ಮಾಡುತ್ತೀರಾ?",qVerifiedLand:"ರಾಜ್ಯದ ಭೂ ದಾಖಲೆ ವ್ಯವಸ್ಥೆಯಲ್ಲಿ ಭೂಮಿ ಪರಿಶೀಲಿತವಾಗಿದೆಯೇ?",
  qNewEnterprise:"ಇದು ಹೊಸ ಉದ್ಯಮ/ಯೋಜನೆಯೇ?",qPriorSubsidy:"ನೀವು/ಈ ಘಟಕ ಈಗಾಗಲೇ ಇದೇ ರೀತಿಯ ಸರ್ಕಾರಿ ಸಹಾಯಧನ ಪಡೆದಿದ್ದೀರಾ?",
  qProjectType:"ಯೋಜನೆಯ ಪ್ರಕಾರ",qProjectCost:"ಪ್ರಸ್ತಾವಿತ ಯೋಜನಾ ವೆಚ್ಚ (₹)",qClass8:"ಕನಿಷ್ಠ 8ನೇ ತರಗತಿ ಉತ್ತೀರ್ಣರಾಗಿದ್ದೀರಾ?",
  qStreetVendor:"ನೀವು ಬೀದಿ ವ್ಯಾಪಾರಿಯೇ?",qVendorCertificate:"ಬೀದಿ ವ್ಯಾಪಾರಿ ಪ್ರಮಾಣಪತ್ರ/ಗುರುತಿನ ಚೀಟಿ ಇದೆಯೇ?",
  qULBSurvey:"ನಗರ ಸ್ಥಳೀಯ ಸಂಸ್ಥೆಯ ವ್ಯಾಪಾರಿ ಸಮೀಕ್ಷೆಯಲ್ಲಿ ನಿಮ್ಮ ಹೆಸರು ಇದೆಯೇ?",qMonthlyIncome:"ಮಾಸಿಕ ಆದಾಯ (₹)",
  qCoveredBySocialSecurity:"EPFO, ESIC ಅಥವಾ NPS ವ್ಯಾಪ್ತಿಯಲ್ಲಿದ್ದೀರಾ?",qCurrentlyUnemployed:"ಪ್ರಸ್ತುತ ಉದ್ಯೋಗವಿಲ್ಲದೆ ಕೆಲಸ ಹುಡುಕುತ್ತಿದ್ದೀರಾ?",
  qRuralResident:"ಗ್ರಾಮೀಣ ಪ್ರದೇಶದಲ್ಲಿ ವಾಸಿಸುತ್ತೀರಾ?",qPoorHousehold:"ಗ್ರಾಮೀಣ ಬಡ ಕುಟುಂಬ ಗುರುತಿಸುವಿಕೆ ಪ್ರಕ್ರಿಯೆಯಲ್ಲಿ ನಿಮ್ಮ ಕುಟುಂಬ ಅರ್ಹವಾಗಿದೆಯೇ?",
  qSpecialGroup:"DDU-GKYಯ ವಯಸ್ಸಿನ ವಿನಾಯಿತಿ ಇರುವ ವಿಶೇಷ ಗುಂಪಿಗೆ ಸೇರಿದ್ದೀರಾ?",qIndianNational:"ನೀವು ಭಾರತೀಯ ನಾಗರಿಕರೇ?",
  qJobRoleEligible:"ಆಯ್ದ ಕೋರ್ಸ್/ಉದ್ಯೋಗದ ಪಾತ್ರದ ಷರತ್ತುಗಳನ್ನು ಪೂರೈಸುತ್ತೀರಾ?",qEPFCovered:"ನಿಮ್ಮ ಉದ್ಯೋಗದಾತ/ಸಂಸ್ಥೆ EPF ವ್ಯಾಪ್ತಿಯಲ್ಲಿದೆಯೇ?",
  qMonthlyWages:"ಮಾಸಿಕ ವೇತನ (₹)",qESICCovered:"ನಿಮ್ಮ ಸಂಸ್ಥೆ ಮತ್ತು ಕೆಲಸದ ಸ್ಥಳ ESI ವ್ಯಾಪ್ತಿಯಲ್ಲಿದೆಯೇ?",qDisability:"ಅಧಿಸೂಚಿತ ಅಂಗವೈಕಲ್ಯವಿದೆಯೇ?",
  qBPL:"ಅರ್ಹ BPL ಕುಟುಂಬದಲ್ಲಿ ಪಟ್ಟಿಯಲ್ಲಿದ್ದೀರಾ?",qAgeRelatedDisability:"ವಯೋಸಹಜ ಅಂಗವೈಕಲ್ಯ/ದೌರ್ಬಲ್ಯವಿದೆಯೇ?",
  qSeniorIncome:"ಪ್ರಸ್ತುತ RVY ಆದಾಯ/BPL ಷರತ್ತನ್ನು ಪೂರೈಸುತ್ತೀರಾ?",qOtherPension:"ಬೇರೆ ಪಿಂಚಣಿ ಪಡೆಯುತ್ತಿದ್ದೀರಾ?",qSeniorOccupation:"ವೃತ್ತಿ ವರ್ಗ",
  yes:"ಹೌದು",no:"ಇಲ್ಲ",chooseAnswer:"ಉತ್ತರ ಆಯ್ಕೆಮಾಡಿ",chooseValue:"ಆಯ್ಕೆಮಾಡಿ",
  statusVerified:"ಮೂಲ ಪರಿಶೀಲಿತ ದಾಖಲೆ",statusManual:"ಕೈಯಾರೆ ಪರಿಶೀಲನೆ ಅಗತ್ಯ",
  matchExplanation:"ಅರ್ಹತಾ ವಿವರಣೆ",officialNotification:"ಅಧಿಕೃತ ಅಧಿಸೂಚನೆ / ಮೂಲ",
  noRelevant:"ಈ ರಾಜ್ಯ ಮತ್ತು ಉದ್ಯೋಗಕ್ಕೆ ಸಂಬಂಧಿಸಿದ ಯೋಜನಾ ದಾಖಲೆಗಳು ಕಂಡುಬಂದಿಲ್ಲ.",
  notAnOfficialDecision:"ಸಾಧ್ಯವಾದ ಹೊಂದಾಣಿಕೆ ಎಂದರೆ ಅನುಮೋದನೆ ಅಥವಾ ಅಧಿಕೃತ ಅರ್ಹತಾ ನಿರ್ಧಾರವಲ್ಲ.",
  readinessNotice:"ಅರ್ಜಿ ಸಿದ್ಧತೆ ಮಾರ್ಗದರ್ಶನ ಮಾತ್ರ. ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ಮೊದಲು ಪ್ರಸ್ತುತ ಅಧಿಕೃತ ಷರತ್ತುಗಳನ್ನು ಪರಿಶೀಲಿಸಿ."
});
Object.assign(translations.hi, {
  navAssistant:"जनसेतु से पूछें", adminPortal:"योजना सत्यापन व्यवस्थापक",
  assistantEyebrow:"आवाज़-आधारित बहुभाषी सहायता",assistantTitle:"अपनी भाषा में जनसेतु से पूछें।",
  assistantDescription:"पात्रता, दस्तावेज़ या अगले कदम के बारे में पूछें। आवाज़ वैकल्पिक है; आप टाइप भी कर सकते हैं।",
  assistantPlaceholder:"किसी योजना के बारे में पूछें…",askButton:"पूछें",speakButton:"बोलें",assistantEmpty:"आपका उत्तर और आधिकारिक स्रोत यहाँ दिखाई देंगे।",
  readAnswer:"उत्तर सुनें",checkingAssistant:"आधिकारिक योजना सूची जाँची जा रही है…",
  readinessTitle:"आवेदन की तैयारी",prepareApplication:"आवेदन तैयार करें",close:"बंद करें",
  resultsCount:"संबंधित योजना रिकॉर्ड",filteredOut:"असंबंधित व्यवसाय और राज्यों की योजनाएँ हटा दी गई हैं।",
  qSocialCategory:"सामाजिक वर्ग",qEconomicCategory:"आर्थिक वर्ग",qAnnualIncome:"वार्षिक पारिवारिक आय (₹)",
  qTopPercentile:"क्या आपने संबंधित कक्षा 12 बोर्ड/स्ट्रीम में 80वें पर्सेंटाइल से ऊपर अंक प्राप्त किए?",
  qRegularCourse:"क्या आप नियमित (दूरस्थ/पत्राचार नहीं) पाठ्यक्रम में पढ़ रहे हैं?",qDiplomaCourse:"क्या यह डिप्लोमा पाठ्यक्रम है?",
  qPostClass12Gap:"क्या कक्षा 12 के बाद पढ़ाई में अयोग्य ठहराने वाला अंतराल था?",qOtherScholarship:"क्या आपको कोई अन्य छात्रवृत्ति या शुल्क प्रतिपूर्ति मिल रही है?",
  qCourseAfter12:"क्या आपका पाठ्यक्रम कक्षा 12 के बाद का है?",qFullTimeCourse:"क्या यह पूर्णकालिक पाठ्यक्रम है?",
  qNotifiedInstitution:"क्या आपका संस्थान आधिकारिक अधिसूचित सूची में है?",qAdmissionCAP:"क्या प्रवेश केंद्रीकृत प्रवेश प्रक्रिया (CAP) से हुआ?",
  qFamilyBeneficiaries:"इस शैक्षणिक वर्ष में इस योजना का लाभ पाने वाले परिवार के सदस्यों की संख्या",qAttendance:"पिछले सेमेस्टर की उपस्थिति (%)",
  qEducationGap:"पाठ्यक्रम के दौरान पढ़ाई का अंतराल (वर्ष)",qInstitutionType:"संस्थान का प्रकार",
  qLandholding:"क्या किसान परिवार के पास आधिकारिक रिकॉर्ड में खेती योग्य भूमि है?",qInstitutionalLand:"क्या भूमि किसी संस्था के नाम पर है?",
  qTaxPayer:"क्या किसान परिवार का कोई सदस्य आयकरदाता है?",qConstitutionalPost:"क्या परिवार का कोई सदस्य वर्तमान/पूर्व संवैधानिक पदाधिकारी है?",
  qGovEmployee:"क्या परिवार का कोई सदस्य अपवर्जित सरकारी सेवा/सेवानिवृत्त श्रेणी में है?",qProfessional:"क्या परिवार का कोई पंजीकृत पेशेवर सक्रिय रूप से अपना पेशा करता है?",
  qNotifiedCrop:"क्या आपकी फसल इस मौसम के लिए अधिसूचित है?",qNotifiedArea:"क्या आपका खेत अधिसूचित क्षेत्र में है?",
  qInsurableInterest:"क्या इस फसल में आपका बीमा योग्य हित है?",qCultivationProof:"क्या आपके पास स्वीकार्य भूमि/किरायेदारी/खेती का प्रमाण है?",
  qFarmerType:"किसान श्रेणी",qAgriculturalActivity:"क्या आप फसल खेती या पात्र सहायक कृषि गतिविधि करते हैं?",qVerifiedLand:"क्या राज्य भूमि रिकॉर्ड प्रणाली में आपकी भूमि सत्यापित है?",
  qNewEnterprise:"क्या यह नया उद्यम/परियोजना है?",qPriorSubsidy:"क्या आपको/इस इकाई को पहले समान सरकारी सब्सिडी मिली है?",
  qProjectType:"परियोजना का प्रकार",qProjectCost:"प्रस्तावित परियोजना लागत (₹)",qClass8:"क्या आपने कम से कम कक्षा आठ उत्तीर्ण की है?",
  qStreetVendor:"क्या आप रेहड़ी-पटरी विक्रेता हैं?",qVendorCertificate:"क्या आपके पास विक्रय प्रमाणपत्र/विक्रेता पहचान पत्र है?",
  qULBSurvey:"क्या आपका नाम शहरी स्थानीय निकाय सर्वेक्षण में है?",qMonthlyIncome:"मासिक आय (₹)",
  qCoveredBySocialSecurity:"क्या आप EPFO, ESIC या NPS के अंतर्गत आते हैं?",qCurrentlyUnemployed:"क्या आप वर्तमान में बेरोज़गार हैं और काम खोज रहे हैं?",
  qRuralResident:"क्या आप ग्रामीण क्षेत्र में रहते हैं?",qPoorHousehold:"क्या आपका परिवार ग्रामीण गरीब पहचान प्रक्रिया के अंतर्गत पात्र है?",
  qSpecialGroup:"क्या आप DDU-GKY की आयु छूट वाली विशेष श्रेणी में आते हैं?",qIndianNational:"क्या आप भारतीय नागरिक हैं?",
  qJobRoleEligible:"क्या आप चुने गए कोर्स/जॉब-रोल की शर्तें पूरी करते हैं?",qEPFCovered:"क्या आपका नियोक्ता/प्रतिष्ठान EPF के अंतर्गत आता है?",
  qMonthlyWages:"मासिक वेतन (₹)",qESICCovered:"क्या आपका प्रतिष्ठान और कार्यस्थल ESI के अंतर्गत आते हैं?",qDisability:"क्या आपको अधिसूचित दिव्यांगता है?",
  qBPL:"क्या आप पात्र BPL परिवार में सूचीबद्ध हैं?",qAgeRelatedDisability:"क्या आपको आयु-संबंधी दिव्यांगता/अशक्तता है?",
  qSeniorIncome:"क्या आप वर्तमान RVY आय/BPL शर्त पूरी करते हैं?",qOtherPension:"क्या आपको कोई अन्य पेंशन मिलती है?",qSeniorOccupation:"व्यवसाय समूह",
  yes:"हाँ",no:"नहीं",chooseAnswer:"उत्तर चुनें",chooseValue:"चुनें",
  statusVerified:"स्रोत-सत्यापित रिकॉर्ड",statusManual:"मैन्युअल सत्यापन आवश्यक",
  matchExplanation:"पात्रता का स्पष्टीकरण",officialNotification:"आधिकारिक अधिसूचना / स्रोत",
  noRelevant:"इस राज्य और व्यवसाय के लिए संबंधित योजना रिकॉर्ड नहीं मिले।",
  notAnOfficialDecision:"संभावित मिलान स्वीकृति या आधिकारिक पात्रता निर्णय नहीं है।",
  readinessNotice:"यह केवल आवेदन-तैयारी मार्गदर्शन है। आवेदन से पहले वर्तमान आधिकारिक शर्तें जाँचें।"
});

const fieldLabels = {
  occupation:"fieldOccupation",state:"fieldState",landholding_farmer_family:"qLandholding",
  institutional_landholder:"qInstitutionalLand",income_tax_payer:"qTaxPayer",
  constitutional_post_holder:"qConstitutionalPost",government_employee_excluded:"qGovEmployee",
  professional_practice_excluded:"qProfessional",crop_in_notified_list:"qNotifiedCrop",
  area_notified:"qNotifiedArea",insurable_interest:"qInsurableInterest",
  cultivation_document_available:"qCultivationProof",farmer_type:"qFarmerType",
  agricultural_activity:"qAgriculturalActivity",cultivable_land_verified:"qVerifiedLand",
  annual_family_income:"qAnnualIncome",monthly_income:"qMonthlyIncome",monthly_wages:"qMonthlyWages",
  age:"ageLabel",social_category:"qSocialCategory",economic_category:"qEconomicCategory",
  class12_top_percentile:"qTopPercentile",regular_course:"qRegularCourse",diploma_course:"qDiplomaCourse",
  post_class12_gap:"qPostClass12Gap",other_scholarship:"qOtherScholarship",course_after_class12:"qCourseAfter12",
  full_time_course:"qFullTimeCourse",institution_notified:"qNotifiedInstitution",admission_via_cap:"qAdmissionCAP",
  family_beneficiaries:"qFamilyBeneficiaries",previous_semester_attendance:"qAttendance",
  education_gap_years:"qEducationGap",institution_type:"qInstitutionType",new_enterprise:"qNewEnterprise",
  prior_government_subsidy:"qPriorSubsidy",project_type:"qProjectType",project_cost:"qProjectCost",
  education_class8:"qClass8",street_vendor:"qStreetVendor",certificate_of_vending:"qVendorCertificate",
  ulb_survey_identified:"qULBSurvey",covered_by_epfo_esic_nps:"qCoveredBySocialSecurity",
  rural_resident:"qRuralResident",poor_household_identified:"qPoorHousehold",special_group:"qSpecialGroup",
  indian_national:"qIndianNational",job_role_eligible:"qJobRoleEligible",unemployed:"qCurrentlyUnemployed",
  establishment_covered:"qEPFCovered",establishment_covered_esic:"qESICCovered",disability:"qDisability",
  bpl_household:"qBPL",age_related_disability:"qAgeRelatedDisability",senior_income_eligible:"qSeniorIncome",
  other_pension:"qOtherPension",occupational_group:"qSeniorOccupation"
};

const profileQuestionSets = {
  student: [
    ["social_category","qSocialCategory","select",[["SC","SC"],["ST","ST"],["OBC","OBC"],["EBC","EBC"],["EWS","EWS"],["General","General"]]],
    ["economic_category","qEconomicCategory","select",[["EBC","EBC"],["EWS","EWS"],["General","General"]]],
    ["annual_family_income","qAnnualIncome","number"],
    ["class12_top_percentile","qTopPercentile","boolean"],["regular_course","qRegularCourse","boolean"],
    ["diploma_course","qDiplomaCourse","boolean"],["post_class12_gap","qPostClass12Gap","boolean"],
    ["other_scholarship","qOtherScholarship","boolean"],["course_after_class12","qCourseAfter12","boolean"],
    ["full_time_course","qFullTimeCourse","boolean"],["institution_notified","qNotifiedInstitution","boolean"],
    ["admission_via_cap","qAdmissionCAP","boolean"],["family_beneficiaries","qFamilyBeneficiaries","number"],
    ["previous_semester_attendance","qAttendance","number"],["education_gap_years","qEducationGap","number"],
    ["institution_type","qInstitutionType","select",[["government","Government"],["aided","Aided"],["private","Private"],["deemed_university","Deemed university"],["self_financed","Self-financed"]]]
  ],
  farmer: [
    ["landholding_farmer_family","qLandholding","boolean"],["institutional_landholder","qInstitutionalLand","boolean"],
    ["income_tax_payer","qTaxPayer","boolean"],["constitutional_post_holder","qConstitutionalPost","boolean"],
    ["government_employee_excluded","qGovEmployee","boolean"],["professional_practice_excluded","qProfessional","boolean"],
    ["crop_in_notified_list","qNotifiedCrop","boolean"],["area_notified","qNotifiedArea","boolean"],
    ["insurable_interest","qInsurableInterest","boolean"],["cultivation_document_available","qCultivationProof","boolean"],
    ["farmer_type","qFarmerType","select",[["owner_cultivator","Owner cultivator"],["tenant_farmer","Tenant farmer"],["oral_lessee","Oral lessee"],["sharecropper","Sharecropper"],["farmer_jlg","Farmer JLG"]]],
    ["agricultural_activity","qAgriculturalActivity","boolean"],["cultivable_land_verified","qVerifiedLand","boolean"]
  ],
  self_employed: [
    ["new_enterprise","qNewEnterprise","boolean"],["prior_government_subsidy","qPriorSubsidy","boolean"],
    ["project_type","qProjectType","select",[["manufacturing","Manufacturing"],["service","Service / business"]]],
    ["project_cost","qProjectCost","number"],["education_class8","qClass8","boolean"],
    ["street_vendor","qStreetVendor","boolean"],["certificate_of_vending","qVendorCertificate","boolean"],
    ["ulb_survey_identified","qULBSurvey","boolean"],["monthly_income","qMonthlyIncome","number"],
    ["covered_by_epfo_esic_nps","qCoveredBySocialSecurity","boolean"]
  ],
  unemployed: [
    ["unemployed","qCurrentlyUnemployed","boolean"],["rural_resident","qRuralResident","boolean"],
    ["poor_household_identified","qPoorHousehold","boolean"],["special_group","qSpecialGroup","boolean"],
    ["indian_national","qIndianNational","boolean"],["job_role_eligible","qJobRoleEligible","boolean"]
  ],
  employed: [
    ["establishment_covered","qEPFCovered","boolean"],["monthly_wages","qMonthlyWages","number"],
    ["establishment_covered_esic","qESICCovered","boolean"],["disability","qDisability","boolean"]
  ],
  senior_citizen: [
    ["bpl_household","qBPL","boolean"],["age_related_disability","qAgeRelatedDisability","boolean"],
    ["senior_income_eligible","qSeniorIncome","boolean"],["other_pension","qOtherPension","boolean"],
    ["occupational_group","qSeniorOccupation","select",[["small_farmer","Small farmer"],["marginal_farmer","Marginal farmer"],["agricultural_labourer","Agricultural labourer"],["weaver","Weaver"],["unorganised_worker","Unorganised worker"]]]
  ]
};

function renderConditionalFields() {
  if (!dynamicFields) return;
  const category = occupationSelect.value;
  const items = profileQuestionSets[category] || [];
  dynamicFields.innerHTML = items.length ? "<div class='conditional-heading'>" + escapeHtml(t("additionalQuestions")) + "</div><div class='fields conditional-fields'>" +
    items.map(([name,label,type,options]) => {
      const labelText = t(label);
      let control = "";
      if (type === "boolean") {
        control = "<select name='" + name + "'><option value=''>" + escapeHtml(t("chooseAnswer")) + "</option><option value='true'>" + escapeHtml(t("yes")) + "</option><option value='false'>" + escapeHtml(t("no")) + "</option></select>";
      } else if (type === "number") {
        control = "<input name='" + name + "' type='number' min='0' step='any' placeholder='" + escapeHtml(t("enterValue")) + "'>";
      } else {
        control = "<select name='" + name + "'><option value=''>" + escapeHtml(t("chooseValue")) + "</option>" + (options || []).map(([value,text]) => "<option value='" + escapeHtml(value) + "'>" + escapeHtml(text) + "</option>").join("") + "</select>";
      }
      return "<label><span>" + escapeHtml(labelText) + "</span>" + control + "</label>";
    }).join("") + "</div>" : "";
}
function collectProfile() {
  const data = Object.fromEntries(new FormData(form).entries());
  for (const key of Object.keys(data)) {
    if (data[key] === "") { delete data[key]; continue; }
    if (booleanFields.has(key)) data[key] = data[key] === "true";
    else if (numberFields.has(key) || key === "age") data[key] = Number(data[key]);
  }
  return data;
}
function localSchemeText(scheme, key) {
  const local = scheme.translations && scheme.translations[currentLanguage];
  return (local && local[key]) || scheme[key] || "";
}
function renderResults(payload) {
  if (!payload.results || payload.results.length === 0) {
    const message = payload.message_key === "complete_profile" ? t("completeProfile") :
      payload.message_key === "no_catalogue" ? t("noCatalogue") : t("noRelevant");
    results.innerHTML = "<div class='empty-icon'>✳</div><h3>" + escapeHtml(t("emptyResultsTitle")) + "</h3><p>" + escapeHtml(message) + "</p>";
    return;
  }
  const cards = payload.results.map(item => {
    const scheme = item.scheme;
    const eligibility = item.eligibility;
    const statusKey = eligibility.status === "potential_match" ? "potentialMatch" :
      eligibility.status === "needs_information" ? "needsInformation" :
      eligibility.status === "needs_review" ? "manualReview" : "notMatched";
    const checks = (eligibility.checks || []).map(check => {
      const label = fieldLabels[check.field] ? t(fieldLabels[check.field]) : (check.label || check.field || "Requirement");
      const status = check.status === "matched" ? t("statusMatched") :
        check.status === "not_matched" ? t("statusNotMatched") : t("statusUnknown");
      return "<li class='check-" + escapeHtml(check.status) + "'><span>" + escapeHtml(label) + "</span><b>" + escapeHtml(status) + "</b></li>";
    }).join("");
    const sourceList = (scheme.sources || []).map(source => "<a class='source' target='_blank' rel='noopener' href='" + escapeHtml(source.url) + "'>" + escapeHtml(source.title) + " ↗</a>").join("");
    const verified = scheme.verification_status === "verified" ? t("statusVerified") : t("statusManual");
    const summary = eligibility.summary;
    const name = localSchemeText(scheme,"name") || scheme.name;
    const description = localSchemeText(scheme,"description") || scheme.description;
    return "<article class='result-card'>" +
      "<div class='result-card-top'><span class='pill " + (eligibility.status === "potential_match" ? "" : "warn") + "'>" + escapeHtml(t(statusKey)) + "</span><span class='verified-label'>" + escapeHtml(verified) + "</span></div>" +
      "<h4>" + escapeHtml(name) + "</h4><p class='scheme-meta'>" + escapeHtml(scheme.state) + " · " + escapeHtml(scheme.category) + "</p>" +
      "<p>" + escapeHtml(description || "") + "</p><p class='match-summary'>" + escapeHtml(t("matchExplanation")) + ": " + escapeHtml(summary) + "</p>" +
      "<div class='result-actions'><button type='button' class='button readiness-trigger' data-readiness-scheme='" + escapeHtml(scheme.id) + "'>" + escapeHtml(t("prepareApplication")) + " ↗</button>" +
      (scheme.application_url ? "<a class='source' target='_blank' rel='noopener' href='" + escapeHtml(scheme.application_url) + "'>" + escapeHtml(t("officialApplication")) + " ↗</a>" : "") + "</div>" +
      "<details><summary>" + escapeHtml(t("viewDetails")) + "</summary><h5>" + escapeHtml(t("eligibilityChecks")) + "</h5><ul class='check-list'>" + checks + "</ul>" +
      "<h5>" + escapeHtml(t("officialNotification")) + "</h5><div class='source-list'>" + sourceList + "</div>" +
      "<p class='verification-note'>" + escapeHtml(scheme.verification_note || scheme.verification_status || "") + "</p></details></article>";
  }).join("");
  results.innerHTML = "<div class='eyebrow'>" + escapeHtml(t("resultsTitle")) + "</div><h3>" + escapeHtml(t("resultsTitle")) + "</h3><p>" + escapeHtml(t("resultsIntro")) + "</p><p class='field-hint'>" + escapeHtml(payload.applicable_count || payload.results.length) + " " + escapeHtml(t("resultsCount")) + ". " + escapeHtml(t("filteredOut")) + "</p>" + cards +
    "<p class='disclaimer'>" + escapeHtml(t("notAnOfficialDecision")) + "</p>";
}
renderResults = function(payload) { lastPayload = payload; return window.__jansethuRenderResults ? window.__jansethuRenderResults(payload) : renderResultsCore(payload); };


function renderResultsCore(payload) {
  if (!payload.results || payload.results.length === 0) {
    const message = payload.message_key === "complete_profile" ? t("completeProfile") :
      payload.message_key === "no_catalogue" ? t("noCatalogue") : t("noRelevant");
    results.innerHTML = "<div class='empty-icon'>✳</div><h3>" + escapeHtml(t("emptyResultsTitle")) + "</h3><p>" + escapeHtml(message) + "</p>";
    return;
  }
  const cards = payload.results.map(item => {
    const scheme = item.scheme, eligibility = item.eligibility;
    const statusKey = eligibility.status === "potential_match" ? "potentialMatch" :
      eligibility.status === "needs_information" ? "needsInformation" :
      eligibility.status === "needs_review" ? "manualReview" : "notMatched";
    const checks = (eligibility.checks || []).map(check => {
      const label = fieldLabels[check.field] ? t(fieldLabels[check.field]) : (check.label || check.field || "Requirement");
      const status = check.status === "matched" ? t("statusMatched") :
        check.status === "not_matched" ? t("statusNotMatched") : t("statusUnknown");
      return "<li class='check-" + escapeHtml(check.status) + "'><span>" + escapeHtml(label) + "</span><b>" + escapeHtml(status) + "</b></li>";
    }).join("");
    const sourceList = (scheme.sources || []).map(source => "<a class='source' target='_blank' rel='noopener' href='" + escapeHtml(source.url) + "'>" + escapeHtml(source.title) + " ↗</a>").join("");
    const name = localSchemeText(scheme,"name") || scheme.name;
    const description = localSchemeText(scheme,"description") || scheme.description;
    const verified = scheme.verification_status === "verified" ? t("statusVerified") : t("statusManual");
    return "<article class='result-card'>" +
      "<div class='result-card-top'><span class='pill " + (eligibility.status === "potential_match" ? "" : "warn") + "'>" + escapeHtml(t(statusKey)) + "</span><span class='verified-label'>" + escapeHtml(verified) + "</span></div>" +
      "<h4>" + escapeHtml(name) + "</h4><p class='scheme-meta'>" + escapeHtml(scheme.state) + " · " + escapeHtml(scheme.category) + "</p>" +
      "<p>" + escapeHtml(description || "") + "</p><p class='match-summary'>" + escapeHtml(t("matchExplanation")) + ": " + escapeHtml(eligibility.summary) + "</p>" +
      "<div class='result-actions'><button type='button' class='button readiness-trigger' data-readiness-scheme='" + escapeHtml(scheme.id) + "'>" + escapeHtml(t("prepareApplication")) + " ↗</button>" +
      (scheme.application_url ? "<a class='source' target='_blank' rel='noopener' href='" + escapeHtml(scheme.application_url) + "'>" + escapeHtml(t("officialApplication")) + " ↗</a>" : "") + "</div>" +
      "<details><summary>" + escapeHtml(t("viewDetails")) + "</summary><h5>" + escapeHtml(t("eligibilityChecks")) + "</h5><ul class='check-list'>" + checks + "</ul><h5>" + escapeHtml(t("officialNotification")) + "</h5><div class='source-list'>" + sourceList + "</div><p class='verification-note'>" + escapeHtml(scheme.verification_note || "") + "</p></details></article>";
  }).join("");
  results.innerHTML = "<div class='eyebrow'>" + escapeHtml(t("resultsTitle")) + "</div><h3>" + escapeHtml(t("resultsTitle")) + "</h3><p>" + escapeHtml(t("resultsIntro")) + "</p><p class='field-hint'>" + escapeHtml(payload.applicable_count || payload.results.length) + " " + escapeHtml(t("resultsCount")) + ". " + escapeHtml(t("filteredOut")) + "</p>" + cards + "<p class='disclaimer'>" + escapeHtml(t("notAnOfficialDecision")) + "</p>";
}
renderResults = renderResultsCore;

async function loadReadiness(schemeId) {
  readinessContent.innerHTML = "<p>" + escapeHtml(t("checking")) + "</p>";
  readinessDialog.showModal();
  try {
    const response = await fetch("/api/readiness", {
      method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({scheme_id:schemeId,profile:collectProfile()})
    });
    if (!response.ok) throw new Error("Request failed");
    const data = await response.json();
    readinessContent.innerHTML =
      "<span class='pill " + (data.verification_status === "verified" ? "" : "warn") + "'>" + escapeHtml(data.verification_status === "verified" ? t("statusVerified") : t("statusManual")) + "</span>" +
      "<p>" + escapeHtml(data.notice) + "</p><h4>" + escapeHtml(t("documents")) + "</h4><ul>" + (data.documents || []).map(item => "<li>" + escapeHtml(item) + "</li>").join("") + "</ul>" +
      "<h4>" + escapeHtml(t("applicationGuidance")) + "</h4><ol>" + (data.steps || []).map(item => "<li>" + escapeHtml(item) + "</li>").join("") + "</ol>" +
      "<h4>" + escapeHtml(t("officialNotification")) + "</h4>" + (data.sources || []).map(source => "<p><a class='source' target='_blank' rel='noopener' href='" + escapeHtml(source.url) + "'>" + escapeHtml(source.title) + " ↗</a></p>").join("") +
      (data.application_url ? "<a class='button' target='_blank' rel='noopener' href='" + escapeHtml(data.application_url) + "'>" + escapeHtml(t("officialApplication")) + " ↗</a>" : "");
  } catch (error) {
    readinessContent.innerHTML = "<p>" + escapeHtml(t("readinessError")) + "</p>";
  }
}

form.addEventListener("submit", async event => {
  event.preventDefault();
  event.stopImmediatePropagation();
  if (!form.reportValidity()) return;
  const data = collectProfile();
  results.innerHTML = "<p>" + escapeHtml(t("checking")) + "</p>";
  try {
    const response = await fetch("/api/match", {
      method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({profile:data})
    });
    if (!response.ok) throw new Error("Request failed");
    lastPayload = await response.json();
    renderResults(lastPayload);
  } catch (error) {
    results.innerHTML = "<h3>" + escapeHtml(t("errorTitle")) + "</h3><p>" + escapeHtml(t("errorMessage")) + "</p>";
  }
}, true);

occupationSelect.addEventListener("change",renderConditionalFields);
languageSelect.addEventListener("change",() => {
  renderConditionalFields();
  if (lastPayload) renderResults(lastPayload);
});
results.addEventListener("click",event => {
  const button = event.target.closest("[data-readiness-scheme]");
  if (button) loadReadiness(button.dataset.readinessScheme);
});
document.querySelector("#close-readiness").addEventListener("click",()=>readinessDialog.close());
readinessDialog.addEventListener("click",event=>{if(event.target===readinessDialog)readinessDialog.close();});
renderConditionalFields();

applyLanguage(currentLanguage);
