(function(){
  var b=document.body;
  var WA='https://wa.me/5548999632985?text='+encodeURIComponent('Olá! Vim pelo site da Fazenda do Rosa e gostaria de mais informações.');
  var cta=b.dataset.cta==='orcamento'?['#orcamento','Orçamento']:b.dataset.cta==='reserva'?['#reservar','Reservar']:['hospedagem.html','Reservar'];
  b.insertAdjacentHTML('afterbegin',
    '<header class="hdr"><button class="hdr-pill menu-btn" id="mb" aria-label="Abrir menu"><i></i>MENU</button>'+
    '<div class="hdr-pill"><nav class="langs"><a class="on" href="#">PT</a><a href="#">EN</a><a href="#">ES</a><a href="#">FR</a></nav>'+
    '<a class="btn-res" href="hospedagem.html">RESERVAR AGORA</a></div></header>'+
    '<div class="veil" id="veil"></div><nav class="drawer" id="dr"><button class="x" id="dx" aria-label="Fechar menu">×</button>'+
    '<a href="index.html">Início</a><a href="hospedagem.html">Hospedagem</a><a href="experiencias.html">Experiências</a>'+
    '<a href="casamentos.html">Casamentos &amp; Eventos</a><a href="blog.html">Diário do Rosa</a>'+
    '<a href="'+WA+'" target="_blank" rel="noopener">WhatsApp</a></nav>');
  b.insertAdjacentHTML('beforeend','<footer class="ftr">'+
    '<address>Santa Catarina<br>Avenida Porto Novo s/n - Praia do Rosa<br>Imbituba, SC - Brasil<br><br>Telefone: <a href="tel:+554833557272">(48) 3355-7272</a><br>Whatsapp: <a href="'+WA+'" target="_blank" rel="noopener">(48) 99963-2985</a></address>'+
    '<img class="logo" src="img/logo-bege-footer.png" alt="Fazenda do Rosa">'+
    '<nav><a href="#">Política de Privacidade</a><a href="#">Trabalhe Conosco</a><a href="#">Como Chegar</a><a href="#">Sustentabilidade</a></nav>'+
    '<nav><a href="#">Como Chegar</a><a href="#">Termos e Condições</a><a href="#">Central de Mídia</a><a href="#">Perguntas Frequentes</a><a href="#">Ficha de Informações</a></nav>'+
    '</footer>'+
    '<div class="mbar"><a class="wa" href="'+WA+'" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .1-1.3c0-.1-.2-.2-.5-.3z"/></svg>WhatsApp</a>'+
    '<a class="go" href="'+cta[0]+'">'+cta[1]+'</a></div>');
  var dr=document.getElementById('dr'),v=document.getElementById('veil');
  function t(o){dr.classList.toggle('open',o);v.classList.toggle('open',o)}
  document.getElementById('mb').onclick=function(){t(true)};
  document.getElementById('dx').onclick=v.onclick=function(){t(false)};

  // carrossel de depoimentos com bolinhas
  var tr=document.querySelector('.depo-track'),dots=document.querySelectorAll('.dots button');
  if(tr&&dots.length){
    var cards=tr.querySelectorAll('.depo');
    dots.forEach(function(d,i){d.onclick=function(){tr.scrollTo({left:cards[i].offsetLeft-tr.offsetLeft-(tr.clientWidth-cards[i].clientWidth)/2,behavior:'smooth'})}});
    tr.addEventListener('scroll',function(){var c=tr.scrollLeft+tr.clientWidth/2,k=0;cards.forEach(function(e,i){if(e.offsetLeft-tr.offsetLeft<c)k=i});dots.forEach(function(d,i){d.classList.toggle('on',i===k)})},{passive:true});
  }
  // ampliar fotos
  var gal=document.querySelectorAll('[data-zoom] img');
  if(gal.length){
    b.insertAdjacentHTML('beforeend','<div class="lightbox" id="lb"><img alt=""></div>');
    var lb=document.getElementById('lb');
    gal.forEach(function(i){i.onclick=function(){lb.querySelector('img').src=i.src;lb.classList.add('open')}});
    lb.onclick=function(){lb.classList.remove('open')};
  }
})();
