const movie = document.querySelector('#movie');
const chapters = [
  [0,'The riverbank'],[8,'Foundations and terrace'],[20,'The mausoleum rises'],
  [39,'Arches and masonry'],[51,'The great dome'],[68,'Four minarets'],
  [78,'Stone and ornament'],[86,'Mosque and jawab'],[95,'A garden of four quarters'],
  [104,'The completed complex'],[113,'Along the Yamuna']
];
const buttons = chapters.map(([time,title],i) => {
  const button = document.createElement('button');
  const minutes = String(Math.floor(time/60)).padStart(2,'0');
  const seconds = String(time%60).padStart(2,'0');
  const stamp = document.createElement('span');
  stamp.textContent = `${String(i+1).padStart(2,'0')} / ${minutes}:${seconds}`;
  button.append(stamp,document.createTextNode(title));
  button.addEventListener('click',()=>{ movie.currentTime=time; movie.play().catch(()=>{}); });
  document.querySelector('#chapters').append(button);
  return button;
});
movie.addEventListener('timeupdate',()=>buttons.forEach((button,i)=>{
  const active=movie.currentTime>=chapters[i][0] && movie.currentTime<(chapters[i+1]?.[0]??120);
  button.classList.toggle('active',active);
  button.setAttribute('aria-pressed',String(active));
}));
const showVideoError=()=>document.querySelector('#video-status').hidden=false;
movie.querySelector('source').addEventListener('error',showVideoError);
movie.addEventListener('error',showVideoError);
if(movie.error || movie.networkState===HTMLMediaElement.NETWORK_NO_SOURCE) showVideoError();
