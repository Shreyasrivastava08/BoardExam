"""Sample UP Board Class 12 questions for all 6 subjects (Tier 3 offline mock PDFs)."""

from __future__ import annotations

# Tuple format: (question_no, text_en, text_hi, marks)
SAMPLE_BANKS: dict[str, list[tuple[str, str, str, int]]] = {
    "physics": [
        ("1(a)", "SI unit of electric field intensity is: (i) N/C (ii) J/C (iii) V·m (iv) C/N", "वैद्युत क्षेत्र की तीव्रता का SI मात्रक है: (i) N/C (ii) J/C (iii) V·m (iv) C/N", 1),
        ("1(b)", "Lenz's law is based on conservation of: (i) Charge (ii) Energy (iii) Mass (iv) Momentum", "लेंज का नियम किसके संरक्षण पर आधारित है: (i) आवेश (ii) ऊर्जा (iii) द्रव्यमान (iv) संवेग", 1),
        ("2(a)", "State Gauss's law in electrostatics and write its mathematical formula.", "स्थिरवैद्युतिकी में गॉस का नियम लिखिए तथा इसका गणितीय सूत्र दीजिए।", 1),
        ("3(a)", "Define drift velocity of free electrons and relate it to electric current.", "मुक्त इलेक्ट्रॉनों के अपवाह वेग को परिभाषित कीजिए तथा इसे वैद्युत धारा से संबंधित कीजिए।", 2),
        ("4(a)", "Derive the lens maker's formula for a thin convex lens placed in air.", "वायु में रखे एक पतले उत्तल लेंस के लिए लेंस मेकर सूत्र का निगमन कीजिए।", 3),
        ("5(a)", "Explain the working of a p-n junction diode as a full-wave rectifier.", "p-n संधि डायोड की पूर्ण तरंग दिष्टकारी के रूप में कार्यविधि समझाइए।", 5),
    ],
    "chemistry": [
        ("1(a)", "Which of the following is a colligative property? (i) Viscosity (ii) Osmotic pressure (iii) Density (iv) Surface tension", "निम्नलिखित में से कौन अणुसंख्य गुणधर्म है? (i) श्यानता (ii) परासरण दाब (iii) घनत्व (iv) पृष्ठ तनाव", 1),
        ("1(b)", "Unit of rate constant for a first-order reaction is: (i) mol L^-1 s^-1 (ii) s^-1 (iii) L mol^-1 s^-1 (iv) none", "प्रथम कोटि की अभिक्रिया के वेग स्थिरांक का मात्रक है: (i) mol L^-1 s^-1 (ii) s^-1 (iii) L mol^-1 s^-1 (iv) कोई नहीं", 1),
        ("2(a)", "State Raoult's law for a solution containing volatile liquids.", "वाष्पशील द्रवों के विलयन के लिए राउल्ट का नियम लिखिए।", 1),
        ("3(a)", "Write the Nernst equation and explain each term.", "नर्नस्ट समीकरण लिखिए तथा प्रत्येक पद को समझाइए।", 2),
        ("4(a)", "Explain Werner's theory of coordination compounds with examples.", "उदाहरण सहित वर्नर के उपसहसंयोजन यौगिक सिद्धांत की व्याख्या कीजिए।", 3),
        ("5(a)", "Describe the mechanism of SN1 and SN2 reactions with suitable examples.", "उपयुक्त उदाहरणों सहित SN1 तथा SN2 अभिक्रियाओं की क्रियाविधि लिखिए।", 5),
    ],
    "biology": [
        ("1(a)", "Double fertilization occurs in: (i) Algae (ii) Bryophytes (iii) Angiosperms (iv) Gymnosperms", "द्विनिषेचन पाया जाता है: (i) शैवाल (ii) ब्रायोफाइट (iii) आवृतबीजी (iv) अनावृतबीजी", 1),
        ("1(b)", "Which enzyme joins DNA fragments? (i) Helicase (ii) Ligase (iii) Polymerase (iv) Lipase", "कौन-सा एंजाइम DNA खंडों को जोड़ता है? (i) हेलिकेज (ii) लाइगेज (iii) पॉलीमरेज (iv) लाइपेज", 1),
        ("2(a)", "Define codominance with one suitable example.", "एक उपयुक्त उदाहरण सहित सहप्रभाविता को परिभाषित कीजिए।", 1),
        ("3(a)", "Differentiate between innate immunity and acquired immunity.", "जन्मजात प्रतिरक्षा तथा उपार्जित प्रतिरक्षा में अंतर लिखिए।", 2),
        ("4(a)", "Explain the structure of a mature embryo sac in flowering plants.", "पुष्पीय पादपों में परिपक्व भ्रूणकोष की संरचना का वर्णन कीजिए।", 3),
        ("5(a)", "Describe Watson and Crick's double helix model of DNA.", "वाटसन एवं क्रिक के DNA द्वि-कुंडलिनी मॉडल का वर्णन कीजिए।", 5),
    ],
    "maths": [
        ("1(a)", "If f(x) = x^2 on R, then f is: (i) one-one (ii) onto (iii) neither (iv) bijective", "यदि R पर f(x) = x^2 हो, तो f है: (i) एकैकी (ii) आच्छादक (iii) दोनों नहीं (iv) एकैकी-आच्छादक", 1),
        ("1(b)", "Value of integral of sin(x) dx is: (i) cos x + C (ii) -cos x + C (iii) tan x + C (iv) sec x + C", "sin(x) dx का समाकलन है: (i) cos x + C (ii) -cos x + C (iii) tan x + C (iv) sec x + C", 1),
        ("2(a)", "Find the principal value of sin^-1(1/2).", "sin^-1(1/2) का मुख्य मान ज्ञात कीजिए।", 1),
        ("3(a)", "Show that the matrix A = [[1, 2], [2, 3]] is symmetric.", "सिद्ध कीजिए कि आव्यूह A = [[1, 2], [2, 3]] सममित है।", 2),
        ("4(a)", "Solve the differential equation dy/dx = (1 + y^2)/(1 + x^2).", "अवकल समीकरण dy/dx = (1 + y^2)/(1 + x^2) को हल कीजिए।", 5),
        ("5(a)", "Using matrices, solve: x + y + z = 6, y + 3z = 11, x - 2y + z = 0.", "आव्यूह विधि से हल कीजिए: x + y + z = 6, y + 3z = 11, x - 2y + z = 0.", 8),
    ],
    "english": [
        ("1(a)", "Read the unseen passage and answer: What is the central theme of the author's argument?", "", 3),
        ("1(b)", "Explain the meaning of the phrase 'a blessing in disguise' as used in the passage.", "", 3),
        ("2(a)", "Write an article in 100-150 words on 'Digital Education in Rural India'.", "", 10),
        ("3(a)", "Change into indirect speech: He said to me, 'Are you preparing for the board exam?'", "", 2),
        ("4(a)", "Why did Franz feel sorry for not learning his French lessons in 'The Last Lesson'?", "", 4),
        ("5(a)", "Write the central idea of the poem 'Keeping Quiet' by Pablo Neruda.", "", 8),
    ],
    "hindi": [
        ("1(a)", "", "'गोदान' उपन्यास के लेखक हैं: (i) जयशंकर प्रसाद (ii) मुंशी प्रेमचंद (iii) महादेवी वर्मा (iv) हजारी प्रसाद द्विवेदी", 1),
        ("1(b)", "", "छायावाद के प्रमुख स्तंभ कवि हैं: (i) कबीर (ii) सूरदास (iii) जयशंकर प्रसाद (iv) तुलसीदास", 1),
        ("2(a)", "", "निम्नलिखित गद्यांश के पाठ और लेखक का नाम लिखिए।", 5),
        ("3(a)", "", "आचार्य हजारी प्रसाद द्विवेदी का साहित्यिक परिचय एवं प्रमुख कृतियाँ लिखिए।", 5),
        ("4(a)", "", "'श्रृंगार रस' अथवा 'करुण रस' का स्थायी भाव तथा उदाहरण लिखिए।", 4),
        ("5(a)", "", "निम्नलिखित में से किसी एक विषय पर निबंध लिखिए: 'पर्यावरण संरक्षण एवं हमारी भूमिका'।", 5),
    ],
}
