import os
from pathlib import Path

def create_directory_if_not_exists(path):
    Path(path).mkdir(parents=True, exist_ok=True)

def generate_pdf_business_report(output_path):
    print("Generating business_report.pdf...")
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    
    doc = SimpleDocTemplate(str(output_path), pagesize=letter)
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=20,
        leading=24,
        spaceAfter=15
    )
    
    section_style = ParagraphStyle(
        'DocSection',
        parent=styles['Heading2'],
        fontSize=14,
        leading=18,
        spaceBefore=12,
        spaceAfter=6
    )
    
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['BodyText'],
        fontSize=10,
        leading=14,
        spaceAfter=10
    )

    story = []
    
    # Page 1
    story.append(Paragraph("Acme Corporation: Annual Financial & Strategic Report FY2025", title_style))
    story.append(Spacer(1, 15))
    story.append(Paragraph("<b>Author:</b> Corporate Strategy & Finance Division<br/><b>Date:</b> October 15, 2025<br/><b>Classification:</b> Internal Only", body_style))
    story.append(Spacer(1, 15))
    
    story.append(Paragraph("1. Executive Summary", section_style))
    story.append(Paragraph(
        "Acme Corporation achieved exceptional growth in the fiscal year 2025, driven by the global expansion "
        "of our cloud products and successful market penetration of our green energy technologies. Despite "
        "macroeconomic challenges, including supply chain constraints and rising energy costs, Acme's "
        "diversified portfolio enabled resilient revenue streams. This report outlines our financial performance, "
        "strategic progress across our main business divisions, and strategic objectives for the upcoming "
        "fiscal year 2026. Our primary objective is to maintain sustainable growth while achieving carbon "
        "neutrality across our operations by 2030.",
        body_style
    ))
    
    story.append(Paragraph("2. Financial Performance Metrics", section_style))
    story.append(Paragraph(
        "In FY2025, Acme Corporation recorded a total revenue of $425.8 million, representing a 14.2% increase "
        "year-over-year. Operating income grew by 18.5% to $78.4 million, driven by operational efficiencies "
        "and automated inventory management. Net profit margin reached 15.3%, up from 14.1% in the previous "
        "fiscal year. Research and Development (R&D) expenditure was $42.5 million, accounting for approximately "
        "10% of total revenue, representing our commitment to continuous innovation.",
        body_style
    ))
    story.append(Paragraph(
        "Capital expenditure (CapEx) was directed primarily toward expanding our green data centers in Europe "
        "and North America. Free cash flow was reported at a robust $62.1 million, providing ample liquidity "
        "for strategic acquisitions and dividend payouts to shareholders in the first quarter of FY2026.",
        body_style
    ))
    
    story.append(PageBreak())  # Force Page 2 to meet the "at least 2 pages" requirement
    
    # Page 2
    story.append(Paragraph("3. Core Business Unit Progress", section_style))
    story.append(Paragraph(
        "<b>Cloud Services Division:</b> This unit remained our largest revenue driver, generating $215.3 million "
        "(50.6% of total revenue). The growth was fueled by the launch of 'Acme OmniCloud v3.0', an enterprise-grade "
        "cloud database platform featuring integrated real-time analytics. Customer retention rate remained "
        "exceptionally high at 94.5%, with a 22% increase in new enterprise contract values.",
        body_style
    ))
    story.append(Paragraph(
        "<b>Green Energy Solutions:</b> Generating $110.5 million, this division experienced the fastest year-over-year "
        "growth at 28.4%. The primary driver was the successful delivery of high-capacity smart grids to municipalities "
        "in Scandinavia and the deployment of our next-generation solar-wind hybrid systems for commercial campuses.",
        body_style
    ))
    story.append(Paragraph(
        "<b>Smart Logistics:</b> The division stabilized at $100.0 million. Focus was placed on migrating legacy fleets "
        "to electric vehicles (EVs) and utilizing AI-driven route optimization. This migration reduced delivery times "
        "by an average of 11.2% and lowered fleet maintenance costs by 15.8%.",
        body_style
    ))
    
    story.append(Paragraph("4. Strategic Objectives for FY2026", section_style))
    story.append(Paragraph(
        "Acme has identified three key pillars for FY2026:<br/>"
        "1. <b>AI Integration:</b> Deploy advanced generative AI capabilities across all cloud products to offer predictive "
        "maintenance and smart document synthesis to our enterprise customers.<br/>"
        "2. <b>Sustainability:</b> Transition 100% of our cloud data centers to renewable energy sources by Q4 FY2026.<br/>"
        "3. <b>Global Expansion:</b> Establish a physical presence and dedicated support hubs in the Asia-Pacific region, "
        "specifically targeting Singapore and Tokyo, to capitalize on the growing cloud demand.",
        body_style
    ))
    
    story.append(Paragraph("5. Risk Management", section_style))
    story.append(Paragraph(
        "Key risks identified include global semiconductor shortages, which could impact our smart grid deployments, "
        "and evolving international data privacy regulations. To mitigate these risks, Acme is diversifying its hardware "
        "suppliers and hiring dedicated regional compliance officers in key operational hubs.",
        body_style
    ))
    
    doc.build(story)
    print("Generated business_report.pdf successfully.")

def generate_pdf_science_paper(output_path):
    print("Generating scientific_paper.pdf...")
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    
    doc = SimpleDocTemplate(str(output_path), pagesize=letter)
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'PaperTitle',
        parent=styles['Heading1'],
        fontSize=18,
        leading=22,
        spaceAfter=15,
        alignment=1 # Centered
    )
    
    abstract_style = ParagraphStyle(
        'PaperAbstract',
        parent=styles['Normal'],
        fontSize=9,
        leading=13,
        leftIndent=30,
        rightIndent=30,
        spaceAfter=15
    )
    
    section_style = ParagraphStyle(
        'PaperSection',
        parent=styles['Heading2'],
        fontSize=12,
        leading=16,
        spaceBefore=12,
        spaceAfter=6
    )
    
    body_style = ParagraphStyle(
        'PaperBody',
        parent=styles['BodyText'],
        fontSize=10,
        leading=14,
        spaceAfter=10
    )

    story = []
    
    # Page 1
    story.append(Paragraph("<b>Quantum Computing Algorithms: An Overview of Shor's and Grover's Implementations</b>", title_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph("<font size=9><b>Dr. Evelyn Thorne, Dr. Marcus Chen</b><br/>Department of Physics and Computer Science, Nexus Science Institute</font>", ParagraphStyle('Authors', parent=styles['Normal'], alignment=1)))
    story.append(Spacer(1, 15))
    
    story.append(Paragraph("<b>Abstract:</b> Quantum computing represents a paradigm shift in processing information. By utilizing quantum mechanical systems, algorithms can solve computational problems that are practically intractable for classical computers. This paper reviews the theoretical foundations of qubit states and focuses on the detailed analysis of two landmark quantum algorithms: Shor's algorithm for prime factorization and Grover's algorithm for unstructured database search. We discuss their algorithmic complexity, physical requirements, and current implementations using superconducting and trapped-ion quantum processors.", abstract_style))
    
    story.append(Paragraph("1. Introduction", section_style))
    story.append(Paragraph(
        "Classical computing relies on bits representing either 0 or 1. In contrast, quantum computing exploits "
        "the quantum mechanical phenomena of superposition and entanglement. A quantum bit, or qubit, can exist "
        "in a linear combination of states, represented as |psi> = alpha|0> + beta|1>, where alpha and beta are "
        "complex numbers satisfying |alpha|^2 + |beta|^2 = 1. This mathematical framework allows quantum computers "
        "to evaluate massive state spaces simultaneously, providing exponential acceleration for specific mathematical "
        "problems. While physical quantum systems are prone to environmental noise and decoherence, the development of "
        "quantum error correction codes (QECC) has made fault-tolerant quantum computing a realistic long-term goal.",
        body_style
    ))
    
    story.append(Paragraph("2. Qubits and Quantum Entanglement", section_style))
    story.append(Paragraph(
        "Quantum entanglement is a unique phenomenon where the state of two or more particles becomes interconnected "
        "in such a way that the state of one cannot be described independently of the state of the others, regardless "
        "of the physical distance separating them. For instance, the Bell state |Phi+> = (|00> + |11>) / sqrt(2) "
        "represents a maximally entangled state. Measuring one qubit collapses its state instantly, which simultaneously "
        "collapses the state of the second qubit. This non-local correlation is a critical resource in quantum "
        "teleportation, superdense coding, and quantum cryptography protocols.",
        body_style
    ))
    
    story.append(PageBreak())  # Force Page 2
    
    # Page 2
    story.append(Paragraph("3. Shor's Algorithm for Prime Factorization", section_style))
    story.append(Paragraph(
        "Shor's algorithm, formulated by Peter Shor in 1994, solves the prime factorization problem in polynomial time. "
        "Specifically, it runs in O((log N)^3) time, whereas the best-known classical algorithm, the General Number "
        "Field Sieve (GNFS), runs in sub-exponential time. The core of Shor's algorithm is the reduction of the factoring "
        "problem to the problem of finding the period of a periodic function, which is achieved on a quantum computer "
        "using the Quantum Fourier Transform (QFT). The ability of Shor's algorithm to factor large integers "
        "poses a direct threat to modern public-key cryptography systems, such as RSA, which rely on the difficulty "
        "of prime factorization to secure global communications.",
        body_style
    ))
    
    story.append(Paragraph("4. Grover's Algorithm for Unstructured Search", section_style))
    story.append(Paragraph(
        "Grover's algorithm, developed by Lov Grover in 1996, provides a quadratic speedup for searching an "
        "unstructured database of N items. Classical search algorithms require O(N) operations in the worst case to "
        "find a specific target. Grover's algorithm accomplishes this task in O(sqrt(N)) operations using quantum "
        "amplitude amplification. The algorithm repeatedly applies a quantum oracle, which flips the sign of the "
        "target state, followed by a diffusion operator (the Grover diffusion operator), which reflects the amplitudes "
        "about their average. By increasing the probability amplitude of the target state, a final measurement yields "
        "the correct index with near certainty.",
        body_style
    ))
    
    story.append(Paragraph("5. Hardware Implementations and Future Outlook", section_style))
    story.append(Paragraph(
        "Currently, two main physical architectures dominate quantum hardware: superconducting qubits (pioneered by "
        "IBM and Google) and trapped-ion systems (pioneered by Honeywell and IonQ). Superconducting systems feature "
        "fast gate speeds but suffer from shorter coherence times and require dilution refrigerators to operate at "
        "millikelvin temperatures. Trapped-ion systems offer high fidelity and long coherence times but have slower "
        "gate execution speeds. The current era, known as Noisy Intermediate-Scale Quantum (NISQ), is characterized "
        "by processors with 50 to several hundred physical qubits without error correction. Overcoming the NISQ "
        "limitations requires significant advances in materials science, cryogenic control systems, and algorithmic "
        "efficiency.",
        body_style
    ))
    
    doc.build(story)
    print("Generated scientific_paper.pdf successfully.")

def generate_docx_factsheet(output_path):
    print("Generating factsheet.docx...")
    import docx
    
    doc = docx.Document()
    
    # Title
    doc.add_heading('Technical Specifications: OmniCore AI Accelerator Box v4.2', 0)
    
    # Author
    p_meta = doc.add_paragraph()
    p_meta.add_run('Manufacturer: ').bold = True
    p_meta.add_run('OmniCore Technologies Inc.\n')
    p_meta.add_run('Document Version: ').bold = True
    p_meta.add_run('4.2.1\n')
    p_meta.add_run('Release Date: ').bold = True
    p_meta.add_run('November 30, 2025')
    
    # Section 1
    doc.add_heading('1. Product Overview', level=1)
    doc.add_paragraph(
        "The OmniCore AI Accelerator Box v4.2 is a high-performance, compact, edge-computing device "
        "engineered specifically for accelerating deep learning inference and real-time computer vision workloads. "
        "Equipped with our custom tensor processing architecture, the v4.2 provides server-grade capabilities "
        "in a rugged, fanless form factor. It is ideal for deployment in industrial robotics, autonomous vehicles, "
        "smart retail hubs, and high-frequency trading terminals. The device integrates seamlessly with standard "
        "AI frameworks, including PyTorch, TensorFlow, and ONNX Runtime, offering an out-of-the-box solution "
        "for developers."
    )
    
    # Section 2
    doc.add_heading('2. Hardware Specifications', level=1)
    
    doc.add_paragraph().add_run('Processor & Tensor Cores:').bold = True
    doc.add_paragraph(
        "• Tensor Processing Units: 16 Core OmniTensor Gen4 Cores\n"
        "• Peak Performance: 120 Tera Operations Per Second (TOPS) in INT8 precision; 60 TFLOPS in FP16 precision\n"
        "• Clock Speed: 1.85 GHz base clock, with automatic boost up to 2.2 GHz under optimal thermal conditions"
    )
    
    doc.add_paragraph().add_run('Memory & Storage Architecture:').bold = True
    doc.add_paragraph(
        "• System Memory: 32 GB Unified LPDDR5 RAM with Error-Correcting Code (ECC) support\n"
        "• Memory Bandwidth: 320 GB/s peak bandwidth\n"
        "• Internal Storage: 512 GB NVMe PCIe Gen4 M.2 Solid State Drive (SSD), expandable up to 2 TB\n"
        "• Cache: 16 MB shared L3 cache for latency minimization"
    )
    
    doc.add_paragraph().add_run('Connectivity & Interfaces:').bold = True
    doc.add_paragraph(
        "• Network: Dual 10-Gigabit Ethernet ports; Wi-Fi 6E (802.11ax) and Bluetooth 5.2 onboard\n"
        "• Input/Output Ports: 4x USB 3.2 Gen2 ports, 2x HDMI 2.1 outputs, and 1x PCIe Gen4 x16 expansion slot\n"
        "• Industrial IO: 16-channel General Purpose Input/Output (GPIO) terminal block for sensor connections"
    )
    
    # Section 3
    doc.add_heading('3. Software & API Integration', level=1)
    doc.add_paragraph(
        "The OmniCore Box runs OmniOS AI Edition, a custom Linux distribution optimized for low-latency scheduling. "
        "The primary software interface is the OmniCore SDK, which includes the 'omnicore-cli' and the Python API "
        "'omnicorepy'. Developers can compile models using the OmniCompiler, which optimizes neural network layers "
        "by fusing activation functions and quantizing weights to INT8 to maximize hardware utilization."
    )
    
    # Sample Code Block
    doc.add_heading('4. Python Integration Example', level=2)
    doc.add_paragraph(
        "To load a compiled model and perform inference on the OmniCore Box, developers can use the following "
        "Python code structure:\n\n"
        "import omnicorepy as oc\n"
        "model = oc.load_model('model_quantized.omni')\n"
        "input_tensor = oc.preprocess_image('frame.jpg')\n"
        "result = model.forward(input_tensor)\n"
        "print(f'Prediction: {result.class_name}, Confidence: {result.confidence}')"
    )
    
    # Section 4
    doc.add_heading('5. Environmental & Power Specifications', level=1)
    doc.add_paragraph(
        "• Power Consumption: 45W typical under load, 90W maximum peak\n"
        "• Power Input: 12V-24V DC input via 4-pin lockable connector (includes external 120W AC-DC adapter)\n"
        "• Operating Temperature: -20°C to 65°C (-4°F to 149°F) ambient temperature with passive cooling\n"
        "• Chassis: IP50 rated dust-resistant aluminum enclosure with integrated heat fins"
    )
    
    doc.save(str(output_path))
    print("Generated factsheet.docx successfully.")

def generate_txt_security_policies(output_path):
    print("Generating security_policies.txt...")
    content = """Acme Corporation: Enterprise Information Security & Data Governance Policy
======================================================================
Author: Chief Information Security Officer (CISO)
Approved By: Executive Board of Directors
Last Revised: August 12, 2025
Document Status: Approved & Active
Classification: INTERNAL ONLY

1. Introduction and Objectives
------------------------------
This document establishes the mandatory security guidelines and data governance policies for Acme Corporation. The primary objective is to protect Acme's intellectual property, client data, and operational systems from unauthorized access, cyber-attacks, and internal leaks. Adherence to this policy is compulsory for all employees, contractors, interns, and third-party vendors accessing Acme systems. Non-compliance will result in disciplinary action, up to and including termination of contract or employment.

2. Data Classification Framework
--------------------------------
Acme classifies information into four distinct tiers, each requiring specific security safeguards:

- Tier 1: Public
  Information approved for public consumption (e.g., product brochures, press releases). No special storage restrictions.
  
- Tier 2: Internal
  Standard business communication, training materials, and operational guidelines. Restricted to active employees and registered contractors. Must be stored on internal company servers or approved cloud folders.
  
- Tier 3: Confidential
  Sensitive business records, marketing plans, and product source codes. Access is granted on a "need-to-know" basis. Must be encrypted at rest and in transit. Sharing externally requires a signed Non-Disclosure Agreement (NDA).
  
- Tier 4: Restricted
  Highly sensitive records (e.g., M&A negotiations, unannounced financial disclosures, employee health records). Access requires explicit written approval from department heads. Must be stored in isolated, multi-factor authenticated systems.

3. Password and Authentication Rules
-------------------------------------
To protect systems against brute-force and credential stuffing attacks, all corporate accounts must enforce the following:
1. Minimum length of 14 characters.
2. Must contain at least one uppercase letter, one lowercase letter, one number, and one special character (e.g., !, @, #, $).
3. Passwords must be changed every 90 days. Re-use of any of the last 6 passwords is prohibited.
4. Multi-Factor Authentication (MFA) is strictly mandatory for all logins, including VPN connections, email access, and cloud storage systems.
5. Accounts will be locked for 30 minutes after 5 consecutive failed login attempts.

4. Remote Work Security Standards
----------------------------------
Employees working remotely must adhere to the following security protocols:
1. All remote connections to internal systems must go through the corporate Virtual Private Network (VPN).
2. Employees are strictly prohibited from using personal devices (laptops, phones, tablets) for company work. Only corporate-issued hardware with pre-installed security agents (EDR) may be used.
3. Accessing public Wi-Fi networks (e.g., at coffee shops, airports) without activating the corporate VPN is strictly prohibited.
4. Laptops must never be left unattended in public spaces. Laptops must be locked (Windows Key + L) when stepping away, even in home environments.

5. Incident Response Protocol
-----------------------------
In the event of a suspected security breach (e.g., malware infection, suspicious network activity, lost corporate laptop, phishing email click):
1. Immediately isolate the device (disconnect from Wi-Fi or unplug network cable).
2. Report the incident to the Security Operations Center (SOC) via email at security-alert@acme.com or call the emergency hotline at extension 9111. Do not attempt to investigate or clean the device yourself.
3. The SOC will evaluate the breach, determine severity, and initiate containment protocols within 15 minutes of receiving the report.
4. Department heads must assist in identifying potential data exposure and notify the legal team if Tier 3 or Tier 4 data is involved.
"""
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Generated security_policies.txt successfully.")

def generate_txt_lunar_faq(output_path):
    print("Generating space_exploration_faq.txt...")
    content = """FAQ: The Artemis Program and Lunar Base Operations
===================================================
Published By: Global Space Exploration Coalition (GSEC)
Revision: 3.1
Date: January 14, 2026
Classification: Public Information

Q1: What is the Artemis Program?
A1: The Artemis Program is an ongoing space exploration program led by NASA in collaboration with international partners, including the European Space Agency (ESA), Japan Aerospace Exploration Agency (JAXA), and Canadian Space Agency (CSA). The primary goal is to land the first woman and the next man on the Moon, specifically targeting the lunar South Pole region. Artemis aims to establish a sustainable, long-term human presence on the Moon, which will serve as a stepping stone for future crewed missions to Mars.

Q2: Who are the international partners and what are their contributions?
A2: The program is highly collaborative:
- NASA leads the overall system integration, launch operations, and provides the Space Launch System (SLS) and Orion spacecraft.
- ESA provides the European Service Module (ESM) for Orion, which supplies power, propulsion, and life support systems.
- JAXA contributes environmental control and life support systems, along with cargo transport capabilities.
- CSA provides the Canadarm3, a next-generation robotic arm for external maintenance of the Gateway space station.
- Various private space companies (e.g., SpaceX, Blue Origin) are contracted to provide Human Landing Systems (HLS) and commercial cargo deliveries.

Q3: How does the Space Launch System (SLS) work?
A3: The SLS is a super heavy-lift launch vehicle designed to propel the Orion spacecraft, its crew, and heavy cargo directly to the Moon. The rocket consists of a core stage powered by four RS-25 liquid engines, assisted by two solid rocket boosters (SRBs) during the first two minutes of flight. Together, they generate a peak thrust of 8.8 million pounds, which is 15% more thrust than the historic Saturn V rocket. Once the boosters and core stage detach, the Interim Cryogenic Propulsion Stage (ICPS) fires to perform the Trans-Lunar Injection (TLI), placing Orion on its trajectory to the Moon.

Q4: What is the Gateway space station?
A4: The Lunar Gateway is a planned small space station that will orbit the Moon in a unique Near-Rectilinear Halo Orbit (NRHO). Unlike the International Space Station (ISS), the Gateway will not be continuously occupied. It will serve as a communication hub, science laboratory, short-term habitation module, and holding area for rovers and other lunar surface robots. Astronauts arriving from Earth in the Orion spacecraft will dock with the Gateway and then transfer to the Human Landing System (HLS) to descend to the lunar surface.

Q5: Where will the Artemis Base Camp be located and why?
A5: The Artemis Base Camp will be established near the Shackleton Crater at the lunar South Pole. This location is strategically chosen for two main reasons:
1. Peaks of eternal light: Certain elevated ridge lines receive continuous or near-continuous sunlight, providing an abundant source of solar energy for power grids.
2. Permanently shadowed craters: Deep crater floors never receive sunlight, creating cold traps where temperatures remain below -200°C. Scientific probes have confirmed that these craters contain significant deposits of water ice. Water ice can be harvested and processed into liquid water for life support, and split into hydrogen and oxygen to produce rocket fuel.

Q6: What are the main hazards of long-term lunar habitation?
A6: Lunar base operations face extreme environmental hazards:
1. Space Radiation: Without a protective atmosphere or magnetic field, astronauts are exposed to solar particle events (SPEs) and galactic cosmic rays (GCRs). Habitat modules must be shielded with thick layers of lunar soil (regolith) or placed inside natural lava tubes.
2. Lunar Dust (Regolith): Moon dust is highly abrasive, jagged, and electrostatically charged. It clings to spacesuits, degrades mechanical seals, and poses respiratory health risks if tracked inside habitats.
3. Extreme Temperature Swings: Regions not permanently shadowed experience lunar days and nights that last about 14 Earth days. Temperatures range from 120°C in the sun to -130°C in the shade.
"""
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Generated space_exploration_faq.txt successfully.")

if __name__ == "__main__":
    data_dir = "./data"
    create_directory_if_not_exists(data_dir)
    
    # Generate files
    generate_pdf_business_report(os.path.join(data_dir, "business_report.pdf"))
    generate_pdf_science_paper(os.path.join(data_dir, "scientific_paper.pdf"))
    generate_docx_factsheet(os.path.join(data_dir, "factsheet.docx"))
    generate_txt_security_policies(os.path.join(data_dir, "security_policies.txt"))
    generate_txt_lunar_faq(os.path.join(data_dir, "space_exploration_faq.txt"))
    
    print("All sample documents generated successfully in the 'data' directory.")
