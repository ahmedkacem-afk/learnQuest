/* Simple form validation enhancement */
/* Only loaded on demand */

function validateForm(form){const fields=form.querySelectorAll('input[required], select[required], textarea[required]');let isValid=true;fields.forEach(field=>{if(!field.value.trim()){field.style.borderColor='#c00';field.setAttribute('aria-invalid','true');isValid=false;}else{field.style.borderColor='#999';field.setAttribute('aria-invalid','false');}});return isValid;}

document.querySelectorAll('form').forEach(form=>{form.addEventListener('submit',e=>{if(!validateForm(form)){e.preventDefault();alert('Please fill all required fields.');}});});
