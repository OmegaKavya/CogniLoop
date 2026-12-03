// Show or hide a password, so a learner can check what they typed. Each button
// names its input in data-toggle-password and swaps its own eye icon.
(function () {
  document.querySelectorAll('button[data-toggle-password]').forEach(function (button) {
    var input = document.getElementById(button.getAttribute('data-toggle-password'));
    var use = button.querySelector('use');
    if (!input) return;
    button.addEventListener('click', function () {
      var showing = input.type === 'text';
      input.type = showing ? 'password' : 'text';
      button.setAttribute('aria-pressed', String(!showing));
      button.setAttribute('aria-label', showing ? 'Show password' : 'Hide password');
      if (use) {
        var href = use.getAttribute('href');
        use.setAttribute('href', href.replace(/#i-eye(-off)?$/, showing ? '#i-eye' : '#i-eye-off'));
      }
      input.focus();
    });
  });
})();
