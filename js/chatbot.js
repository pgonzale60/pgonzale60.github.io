document.addEventListener('DOMContentLoaded', () => {
    const chatbot = document.getElementById('chatbot-assistant');
    if (!chatbot) {
        return;
    }

    const toggleBtn = chatbot.querySelector('.chatbot__toggle');
    const closeBtn = chatbot.querySelector('.chatbot__close');
    const windowEl = chatbot.querySelector('.chatbot__window');
    const form = chatbot.querySelector('.chatbot__form');
    const input = chatbot.querySelector('#chatbot-input');
    const messages = chatbot.querySelector('.chatbot__messages');

    const fallbackMessage = "Ask about Pablo's skills, projects/case studies, CV, contact, or availability.";
    const responses = [
        {
            keywords: ['hello', 'hi', 'hey', 'hola', 'hallo'],
            answer: "Hi there! I'm Pablo's assistant. Ask about his skills, recent projects, CV, or how to get in touch."
        },
        {
            keywords: ['skill', 'skills', 'tech', 'stack'],
            answer: 'Long-read genome assembly, comparing genomes, and building Nextflow pipelines. Mostly Python, R and Bash, with Docker, Singularity, Slurm and AWS.'
        },
        {
            keywords: ['project', 'projects', 'case study', 'case studies', 'portfolio'],
            answer: 'He is studying how worms that discard part of their DNA choose where to cut. For that he designed cbmdiscovery, a Nextflow pipeline: github.com/pgonzale60/cbmdiscovery. At Oxford Nanopore he co-developed wf-pgx, a pharmacogenomics workflow.'
        },
        {
            keywords: ['ai', 'llm', 'automation'],
            answer: 'He uses AI coding agents for genome analysis and checks what they produce. In one project, 100 of 180 reported chromosome ends turned out to be artificial.'
        },
        {
            keywords: ['cv', 'resume', 'curriculum'],
            answer: 'View CV online: assets/cv.html — Download PDF: assets/cv.pdf'
        },
        {
            keywords: ['contact', 'email', 'reach', 'linkedin', 'connect'],
            answer: 'Email: pgonzale60@gmail.com • LinkedIn: linkedin.com/in/pablo-gonzález-de-la-rosa-1b663a99'
        },
        {
            keywords: ['experience', 'background', 'bio', 'about'],
            answer: 'Independent researcher since August 2026. Before that, two years at Oxford Nanopore building Nextflow pipelines, and a PhD at Cambridge and the Wellcome Sanger Institute on how nematode chromosomes evolve.'
        },
        {
            keywords: ['availability', 'available', 'hire', 'hiring', 'job', 'role', 'relocate'],
            answer: 'Pablo is open to research and bioinformatics roles, and happy to relocate. Email: pgonzale60@gmail.com'
        },
        {
            keywords: ['publications', 'papers', 'scholar'],
            answer: 'Full publications: scholar.google.com/citations?user=PN9jm-QAAAAJ'
        }
    ];

    const isWindowOpen = () => windowEl.classList.contains('chatbot__window--visible');

    const openWindow = () => {
        windowEl.classList.add('chatbot__window--visible');
        windowEl.setAttribute('aria-hidden', 'false');
        toggleBtn.setAttribute('aria-expanded', 'true');
        setTimeout(() => {
            input.focus();
        }, 150);
    };

    const closeWindow = () => {
        windowEl.classList.remove('chatbot__window--visible');
        windowEl.setAttribute('aria-hidden', 'true');
        toggleBtn.setAttribute('aria-expanded', 'false');
        toggleBtn.focus();
    };

    const scrollMessagesToBottom = () => {
        messages.scrollTop = messages.scrollHeight;
    };

    const addMessage = (text, type) => {
        const message = document.createElement('div');
        message.classList.add('chatbot__message');
        message.classList.add(type === 'user' ? 'chatbot__message--user' : 'chatbot__message--bot');
        message.textContent = text;
        messages.appendChild(message);
        scrollMessagesToBottom();
    };

    const findResponse = (message) => {
        const sanitized = message.toLowerCase();
        for (const item of responses) {
            if (item.keywords.some((keyword) => new RegExp(`\\b${keyword}\\b`).test(sanitized))) {
                return item.answer;
            }
        }
        return fallbackMessage;
    };

    toggleBtn.addEventListener('click', () => {
        if (isWindowOpen()) {
            closeWindow();
        } else {
            openWindow();
        }
    });

    closeBtn.addEventListener('click', () => {
        if (isWindowOpen()) {
            closeWindow();
        }
    });

    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape' && isWindowOpen()) {
            closeWindow();
        }
    });

    form.addEventListener('submit', (event) => {
        event.preventDefault();
        const userInput = input.value.trim();
        if (!userInput) {
            return;
        }

        addMessage(userInput, 'user');
        input.value = '';

        setTimeout(() => {
            const response = findResponse(userInput);
            addMessage(response, 'bot');
        }, 400);
    });

    toggleBtn.setAttribute('aria-expanded', 'false');
    windowEl.setAttribute('aria-hidden', 'true');
});
