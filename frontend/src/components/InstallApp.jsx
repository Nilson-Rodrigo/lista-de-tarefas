import { useEffect, useRef, useState } from "react";
import { Download, Smartphone, X } from "lucide-react";

export default function InstallApp({ compact = false }) {
  const [prompt, setPrompt] = useState(null);
  const [installed, setInstalled] = useState(() => window.matchMedia("(display-mode: standalone)").matches || navigator.standalone === true);
  const [help, setHelp] = useState(false);
  const dialog = useRef(null);
  useEffect(() => {
    function onPrompt(event) { event.preventDefault(); setPrompt(event); }
    function onInstalled() { setInstalled(true); setPrompt(null); setHelp(false); }
    window.addEventListener("beforeinstallprompt", onPrompt);
    window.addEventListener("appinstalled", onInstalled);
    return () => {
      window.removeEventListener("beforeinstallprompt", onPrompt);
      window.removeEventListener("appinstalled", onInstalled);
    };
  }, []);
  useEffect(() => { if (help) dialog.current?.showModal(); }, [help]);
  async function install() {
    if (prompt) {
      try { await prompt.prompt(); await prompt.userChoice; }
      catch { setHelp(true); }
      finally { setPrompt(null); }
    } else setHelp(true);
  }
  if (installed) return null;
  return <>
    <button className={compact ? "icon-button mobile-install" : "install-button"} onClick={install} aria-label="Instalar aplicativo" title="Instalar aplicativo"><Download size={18}/>{!compact && "Instalar aplicativo"}</button>
    {help && <dialog ref={dialog} className="modal install-modal" onCancel={e => {e.preventDefault(); setHelp(false);}}>
      <div className="modal-heading"><div><Smartphone size={30}/><h2>Leve suas tarefas com você</h2></div><button className="icon-button" aria-label="Fechar instruções" onClick={() => setHelp(false)}><X size={22}/></button></div>
      <p><strong>Android:</strong> abra o site no Chrome, toque no menu ⋮ e escolha Instalar app ou Adicionar à tela inicial.</p>
      <p><strong>iPhone:</strong> abra o site no Safari, toque em Compartilhar e depois em Adicionar à Tela de Início.</p>
      <p>O aplicativo abre sem internet após a primeira visita, mas é necessário estar online para sincronizar as tarefas com a API.</p>
      <div className="modal-actions"><button className="primary-button" onClick={() => setHelp(false)}>Entendi</button></div>
    </dialog>}
  </>;
}
