/* Avisos da Mentoria PAS com o app fechado. Não guarda páginas: o app continua vindo sempre da internet. */
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('push',e=>{let d={};try{d=e.data.json()}catch(x){}
  e.waitUntil(self.registration.showNotification(d.titulo||'Mentoria PAS',{body:d.texto||'Abra o app para ver.',icon:'/professor.jpg',badge:'/professor.jpg'}))});
self.addEventListener('notificationclick',e=>{e.notification.close();
  e.waitUntil(self.clients.matchAll({type:'window',includeUncontrolled:true}).then(async l=>{if(l.length){l[0].postMessage('pedidos');try{return await l[0].focus()}catch(x){}}return self.clients.openWindow('/#professor')}))});
