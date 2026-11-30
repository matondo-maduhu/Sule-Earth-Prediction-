/* Badilisha barua pepe ya mawasiliano HAPA MARA MOJA tu; inaonekana kwenye kurasa zote za sheria. */
var CONTACT_EMAIL = "sulenila20@gmail.com";
var APP_NAME = "Earth Prediction";
(function(){
  var l; try{ l = localStorage.getItem("lang")==="sw" ? "sw" : "en"; }catch(e){ l="en"; }
  function set(x){ l=x; try{localStorage.setItem("lang",x)}catch(e){}
    document.documentElement.lang=x;
    document.querySelectorAll("[data-l]").forEach(function(e){ e.classList.toggle("hide", e.dataset.l!==x) });
    document.querySelectorAll(".lg button").forEach(function(b){ b.classList.toggle("on", b.dataset.s===x) });
    document.title = (x==="sw"? document.body.dataset.tsw : document.body.dataset.ten) + " - " + APP_NAME; }
  document.addEventListener("DOMContentLoaded", function(){
    document.querySelectorAll(".ce").forEach(function(e){ e.innerHTML='<a href="mailto:'+CONTACT_EMAIL+'">'+CONTACT_EMAIL+'</a>'; });
    document.querySelectorAll(".lg button").forEach(function(b){ b.onclick=function(){ set(b.dataset.s) } });
    set(l);
  });
})();
