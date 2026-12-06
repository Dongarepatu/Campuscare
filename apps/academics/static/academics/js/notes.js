// small helper: prevent accidental POST-trigger from approve links if you prefer confirmation
document.addEventListener('click', function(e){
  const el = e.target.closest('a[data-confirm]');
  if(!el) return;
  if(!confirm(el.getAttribute('data-confirm'))){
    e.preventDefault();
  }
});
