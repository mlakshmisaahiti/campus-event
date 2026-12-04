document.addEventListener('DOMContentLoaded', () => {
  if (window.lucide) window.lucide.createIcons();

  const menu = document.querySelector('.menu-toggle');
  const nav = document.querySelector('.nav-links');
  if (menu && nav) menu.addEventListener('click', () => {
    const open = nav.classList.toggle('open');
    menu.setAttribute('aria-expanded', String(open));
  });

  document.querySelectorAll('.profile-button').forEach(button => {
    button.addEventListener('click', event => {
      event.stopPropagation();
      button.closest('.profile-menu').classList.toggle('open');
    });
  });
  document.addEventListener('click', () => document.querySelectorAll('.profile-menu.open').forEach(item => item.classList.remove('open')));

  document.querySelectorAll('[data-count]').forEach(el => {
    const target = Number(el.dataset.count || 0);
    el.textContent = target;
  });

  document.querySelectorAll('[data-validate]').forEach(form => {
    form.addEventListener('submit', event => {
      const invalid = [...form.querySelectorAll('[required]')].filter(field => !field.value.trim());
      invalid.forEach(field => {
        field.classList.add('invalid');
        let error = field.parentElement.querySelector('.js-error');
        if (!error) {
          error = document.createElement('div');
          error.className = 'field-error js-error';
          field.parentElement.appendChild(error);
        }
        error.textContent = 'This field is required.';
      });
      if (invalid.length) event.preventDefault();
    });
  });

  document.querySelectorAll('input[type="file"][accept*="image"]').forEach(input => {
    input.addEventListener('change', () => {
      const file = input.files[0];
      if (!file) return;
      if (file.size > 2 * 1024 * 1024) {
        alert('Image size must not exceed 2 MB.');
        input.value = '';
        return;
      }
      const preview = document.querySelector('#profile-preview');
      if (preview) {
        preview.src = URL.createObjectURL(file);
      }
    });
  });

  document.querySelectorAll('.toast').forEach(toast => setTimeout(() => toast.classList.add('hide'), 4200));
  document.querySelectorAll('[data-confirm]').forEach(link => link.addEventListener('click', event => {
    if (!confirm(link.dataset.confirm)) event.preventDefault();
  }));
});
