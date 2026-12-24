const root=document.documentElement
const validTheme=v=>['light','dark','system'].includes(v)
if(!validTheme(root.dataset.theme)){
 try{root.dataset.theme=localStorage.getItem('floodstitch.theme')||'system'}catch{root.dataset.theme='system'}
}
let writing=Promise.resolve()
addEventListener('DOMContentLoaded',()=>{
 const select=document.getElementById('theme'),status=document.getElementById('themeStatus')
 select.value=root.dataset.theme
 select.onchange=()=>{
  const value=select.value
  root.dataset.theme=value
  try{localStorage.setItem('floodstitch.theme',value)}catch{}
  writing=writing.then(async()=>{
   try{if(!(await fetch('theme',{method:'POST',body:value})).ok)throw Error();status.textContent=''}
   catch{status.textContent='Theme active for this session. Retry to save.'}
  })
 }
})
