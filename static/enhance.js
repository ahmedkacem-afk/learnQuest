/* LearnQuest - Optional Enhancement Scripts */
/* Lazy-loaded only when requested by users */

/* Load external CSS enhancement */
function loadEnhancementCSS(){const link=document.createElement('link');link.rel='stylesheet';link.href='/static/style.css';document.head.appendChild(link);}

/* Load form validation enhancement */
function loadFormValidation(){const script=document.createElement('script');script.src='/static/form-validator.js';document.body.appendChild(script);}

/* Load analytics (privacy-respecting) */
function loadAnalytics(){if(localStorage.getItem('analytics-consent')==='yes'){const script=document.createElement('script');script.src='/static/analytics.js';document.body.appendChild(script);}}

/* Dark mode toggle */
function toggleDarkMode(){const isDark=localStorage.getItem('dark-mode')==='yes';localStorage.setItem('dark-mode',!isDark);document.documentElement.style.colorScheme=isDark?'light':'dark';}

/* Page transition animations */
function enableAnimations(){const style=document.createElement('style');style.textContent='*{transition:opacity 0.3s ease}@media(prefers-reduced-motion:reduce){*{transition:none}}';document.head.appendChild(style);}
