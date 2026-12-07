
import { useEffect, useState } from "react";
import {
  entrar,
  cadastrar,
  obterUsuarioAtual,
  sair,
  type Usuario,
} from "./services/auth";
import "./App.css";
import {
  listarCampanhas,
  criarCampanha,
  excluirCampanha,
  buscarCampanhaPorCodigo,
  listarMeusPersonagens,
  solicitarEntradaCampanha,
  type Campanha,
  type CampanhaEncontrada,
  type Personagem
} from "./services/campanhas";

function Login({ onLogin }: { onLogin: (usuario: Usuario) => void }) {
  const [modoCadastro, setModoCadastro] = useState(false);
  const [nome, setNome] = useState("");
  const [email, setEmail] = useState("");
  const [senha, setSenha] = useState("");
  const [mostrarSenha, setMostrarSenha] = useState(false);
  const [carregando, setCarregando] = useState(false);
  const [erro, setErro] = useState("");

  async function enviarFormulario(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    setErro("");
    setCarregando(true);

    try {
      let usuario: Usuario;

      if (modoCadastro) {
        usuario = await cadastrar(nome.trim(), email.trim(), senha);
      } else {
        usuario = await entrar(email.trim(), senha);
      }

      onLogin(usuario);
    } catch (error) {
      setErro(
        error instanceof Error
          ? error.message
          : "Ocorreu um erro ao tentar entrar.",
      );
    } finally {
      setCarregando(false);
    }
  }

  return (
    <main className="login-page">
      <div className="login-background-decoration decoration-one" />
      <div className="login-background-decoration decoration-two" />

      <section className="login-panel">
        <div className="login-brand">
          <div className="login-brand-icon">⚔</div>

          <div>
            <h1>CombatForge</h1>
            <span>FORJE SUA LENDA</span>
          </div>
        </div>

        <div className="login-heading">
          <span className="login-eyebrow">
            {modoCadastro ? "COMECE SUA JORNADA" : "SEU CENTRO DE COMANDO"}
          </span>

          <h2>
            {modoCadastro ? "Crie sua conta" : "Bem-vindo de volta"}
          </h2>

          <p>
            {modoCadastro
              ? "Prepare-se para escrever sua própria lenda."
              : "Suas aventuras estão esperando por você."}
          </p>
        </div>

        <form className="login-form" onSubmit={enviarFormulario}>
          {modoCadastro && (
            <div className="login-field">
              <label htmlFor="nome">Nome de aventureiro</label>

              <input
                id="nome"
                type="text"
                placeholder="Como devemos chamar você?"
                value={nome}
                onChange={(event) => setNome(event.target.value)}
                required
                maxLength={100}
              />
            </div>
          )}

          <div className="login-field">
            <label htmlFor="email">E-mail</label>

            <input
              id="email"
              type="email"
              placeholder="seu@email.com"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              required
            />
          </div>

          <div className="login-field">
            <label htmlFor="senha">Senha</label>

            <div className="password-input-wrapper">
              <input
                id="senha"
                type={mostrarSenha ? "text" : "password"}
                placeholder="Digite sua senha"
                value={senha}
                onChange={(event) => setSenha(event.target.value)}
                required
                minLength={modoCadastro ? 8 : 1}
                maxLength={128}
              />

              <button
                type="button"
                className="show-password-button"
                onClick={() => setMostrarSenha(!mostrarSenha)}
              >
                {mostrarSenha ? "Ocultar" : "Mostrar"}
              </button>
            </div>

            {modoCadastro && (
              <small className="password-hint">
                A senha deve ter pelo menos 8 caracteres.
              </small>
            )}
          </div>

          {!modoCadastro && (
            <div className="login-options">
              <label className="remember-option">
                <input type="checkbox" />
                <span>Manter conectado</span>
              </label>

              <button
                type="button"
                className="forgot-password-button"
                onClick={() =>
                  alert("A recuperação de senha será implementada depois.")
                }
              >
                Esqueceu a senha?
              </button>
            </div>
          )}

          {erro && (
            <p className="login-error" role="alert">
              {erro}
            </p>
          )}

          <button
            type="submit"
            className="login-submit-button"
            disabled={carregando}
          >
            {carregando
              ? "Aguarde..."
              : modoCadastro
                ? "Criar conta"
                : "Entrar"}

            {!carregando && <span>→</span>}
          </button>
        </form>

        <div className="login-switch">
          <span>
            {modoCadastro
              ? "Já possui uma conta?"
              : "Ainda não tem uma conta?"}
          </span>

          <button
            type="button"
            disabled={carregando}
            onClick={() => {
              setModoCadastro(!modoCadastro);
              setErro("");
            }}
          >
            {modoCadastro ? "Entrar" : "Criar conta"}
          </button>
        </div>

        <div className="login-divider">
          <span>✦</span>
        </div>

        <p className="login-footer">
          Que suas histórias sejam lendárias.
        </p>
      </section>

      <footer className="login-bottom">
        <span>COMBATFORGE</span>
        <span>UM MUNDO DE AVENTURAS</span>
      </footer>
    </main>
  );
}


function Dashboard({ onLogout, usuario }: { onLogout: () => void; usuario: Usuario; }) {

  const [campanhaParaExcluir, setCampanhaParaExcluir] =
  useState<Campanha | null>(null);

const [excluindoCampanha, setExcluindoCampanha] = useState(false);
const [erroExclusao, setErroExclusao] = useState("");
const [codigoCopiadoId, setCodigoCopiadoId] = useState<number | null>(null);
const [pagina, setPagina] = useState("Visão geral");
const [busca, setBusca] = useState("");

  const [campanhas, setCampanhas] = useState<Campanha[]>([]);
  const [carregandoCampanhas, setCarregandoCampanhas] = useState(true);
  const [erroCampanhas, setErroCampanhas] = useState("");

const [modalCriacaoAberto, setModalCriacaoAberto] = useState(false);
const [nomeNovaCampanha, setNomeNovaCampanha] = useState("");
const [descricaoNovaCampanha, setDescricaoNovaCampanha] = useState("");
const [salvandoCampanha, setSalvandoCampanha] = useState(false);
const [erroCriacao, setErroCriacao] = useState("");

const [modalEntradaAberto, setModalEntradaAberto] = useState(false);
const [codigoConvite, setCodigoConvite] = useState("");
const [campanhaEncontrada, setCampanhaEncontrada] =
  useState<CampanhaEncontrada | null>(null);

const [personagensDisponiveis, setPersonagensDisponiveis] =
  useState<Personagem[]>([]);

const [personagemSelecionado, setPersonagemSelecionado] = useState("");
const [buscandoCampanha, setBuscandoCampanha] = useState(false);
const [enviandoSolicitacao, setEnviandoSolicitacao] = useState(false);
const [erroEntrada, setErroEntrada] = useState("");
const [sucessoEntrada, setSucessoEntrada] = useState(false);

  useEffect(() => {
    async function carregarCampanhas() {
      try {
        setErroCampanhas("");

        const dados = await listarCampanhas();
        setCampanhas(dados);
      } catch (error) {
        setErroCampanhas(
          error instanceof Error
            ? error.message
            : "Erro ao carregar campanhas.",
        );
      } finally {
        setCarregandoCampanhas(false);
      }
    }

    carregarCampanhas();
  }, []);

const campanhasFiltradas = campanhas.filter((campanha) =>
  campanha.nome.toLowerCase().includes(busca.toLowerCase()),
);


  const menu = [
    { nome: "Visão geral", simbolo: "⌂" },
    { nome: "Minhas campanhas", simbolo: "⚔" },
    { nome: "Personagens", simbolo: "♙" },
    { nome: "Criaturas", simbolo: "♜" },
  ];


  async function copiarCodigoConvite(campanha: Campanha) {
    try {
      await navigator.clipboard.writeText(campanha.codigo_convite);
      setCodigoCopiadoId(campanha.id);
    } catch {
      window.prompt("Copie o código de convite:", campanha.codigo_convite);
    }
  }

  async function confirmarExclusao() {
    if (!campanhaParaExcluir) return;

    setExcluindoCampanha(true);
    setErroExclusao("");

    try {
      await excluirCampanha(campanhaParaExcluir.id);

      setCampanhas((atuais) =>
        atuais.filter((campanha) => campanha.id !== campanhaParaExcluir.id),
      );

      setCampanhaParaExcluir(null);
    } catch (error) {
      setErroExclusao(
        error instanceof Error
          ? error.message
          : "Não foi possível excluir a campanha.",
      );
    } finally {
      setExcluindoCampanha(false);
    }
  }

  async function salvarNovaCampanha(event: React.FormEvent<HTMLFormElement>) {
  event.preventDefault();

  const nome = nomeNovaCampanha.trim();
  const descricao = descricaoNovaCampanha.trim();

  if (!nome) {
    setErroCriacao("Informe o nome da campanha.");
    return;
  }

  setSalvandoCampanha(true);
  setErroCriacao("");

  try {
    const novaCampanha = await criarCampanha(
      nome,
      descricao || null,
    );

    setCampanhas((atuais) => [novaCampanha, ...atuais]);

    setNomeNovaCampanha("");
    setDescricaoNovaCampanha("");
    setModalCriacaoAberto(false);
  } catch (error) {
    setErroCriacao(
      error instanceof Error
        ? error.message
        : "Não foi possível criar a campanha.",
    );
  } finally {
    setSalvandoCampanha(false);
  }
  }
  async function buscarCampanhaConvite() {
  setErroEntrada("");
  setCampanhaEncontrada(null);
  setPersonagensDisponiveis([]);
  setPersonagemSelecionado("");
  setSucessoEntrada(false);

  const codigo = codigoConvite.trim();

  if (codigo.length !== 12) {
    setErroEntrada("O código de convite deve ter 12 caracteres.");
    return;
  }

  setBuscandoCampanha(true);

  try {
    const campanha = await buscarCampanhaPorCodigo(codigo);
    const personagens = await listarMeusPersonagens();

    setCampanhaEncontrada(campanha);
    setPersonagensDisponiveis(personagens);
  } catch (error) {
    setErroEntrada(
      error instanceof Error
        ? error.message
        : "Não foi possível buscar a campanha.",
    );
  } finally {
    setBuscandoCampanha(false);
  }
}

async function enviarSolicitacaoEntrada(
  event: React.FormEvent<HTMLFormElement>,
) {
  event.preventDefault();
  setErroEntrada("");

  if (!personagemSelecionado) {
    setErroEntrada("Selecione um personagem.");
    return;
  }

  setEnviandoSolicitacao(true);

  try {
    await solicitarEntradaCampanha(
      codigoConvite,
      Number(personagemSelecionado),
    );

    setSucessoEntrada(true);
  } catch (error) {
    setErroEntrada(
      error instanceof Error
        ? error.message
        : "Não foi possível enviar a solicitação.",
    );
  } finally {
    setEnviandoSolicitacao(false);
  }
}
  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">⚔</div>
          <div>
            <h1>CombatForge</h1>
            <span>FORJE SUA LENDA</span>
          </div>
        </div>

        <div className="menu-label">MENU PRINCIPAL</div>

        <nav className="navigation">
          {menu.map((item) => (
            <button
              key={item.nome}
              className={`nav-item ${pagina === item.nome ? "active" : ""}`}
              onClick={() => setPagina(item.nome)}
            >
              <span className="nav-symbol">{item.simbolo}</span>
              {item.nome}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="user-card">
            <div className="avatar">
              {usuario.nome.charAt(0).toUpperCase()}
            </div>

            <div className="user-info">
              <strong>{usuario.nome}</strong>
              <span>Mestre de RPG</span>
            </div>
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="breadcrumb">
            <span>CombatForge</span>
            <span className="breadcrumb-separator">/</span>
            <strong>{pagina}</strong>
          </div>

          <div className="topbar-right">
            <span className="online-status">
              <span className="status-dot" />
              Sistema online
            </span>

            <div className="avatar">
              {usuario.nome.charAt(0).toUpperCase()}
            </div>

            <button
              className="topbar-logout"
              onClick={onLogout}
              title="Sair da conta"
            >
              ↪ Sair
            </button>
          </div>
        </header>

        <section className="page-content">
          <div className="welcome-section">
  <div>
    <div className="eyebrow">SEU CENTRO DE AVENTURAS</div>

    <h2>Bem-vindo, {usuario.nome}!</h2>

    <p>
      Prepare-se para novas aventuras e histórias lendárias.
    </p>
  </div>

            <div className="welcome-actions">
              <button
                className="primary-button"
                onClick={() => {
                  setErroEntrada("");
                  setCodigoConvite("");
                  setCampanhaEncontrada(null);
                  setSucessoEntrada(false);
                  setModalEntradaAberto(true);
                }}
              >
                Entrar em campanha
              </button>

              <button
                className="primary-button"
                onClick={() => {
                  setErroCriacao("");
                  setModalCriacaoAberto(true);
                }}
              >
                <span>＋</span> Criar campanha
              </button>
            </div>
          </div>

          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-icon purple-icon">⚔</div>
              <div className="stat-info">
                <span>Campanhas</span>
                <strong>{campanhas.length}</strong>
                <small>Suas aventuras</small>
              </div>
            </div>

            <div className="stat-card">
              <div className="stat-icon blue-icon">♙</div>
              <div className="stat-info">
                <span>Personagens</span>
                <strong>7</strong>
                <small>Heróis registrados</small>
              </div>
            </div>

            <div className="stat-card">
              <div className="stat-icon orange-icon">♜</div>
              <div className="stat-info">
                <span>Criaturas</span>
                <strong>12</strong>
                <small>Em seu bestiário</small>
              </div>
            </div>
          </div>

          <section className="campaign-section">
            <div className="section-heading">
              <div>
                <h3>Suas campanhas</h3>
                <p>Continue de onde suas aventuras pararam.</p>
              </div>

              <div className="campaign-actions">
                <div className="search-box">
                  <span>⌕</span>
                  <input
                    type="text"
                    placeholder="Buscar campanha..."
                    value={busca}
                    onChange={(event) => setBusca(event.target.value)}
                  />
                </div>
              </div>
            </div>

            
            <div className="campaign-grid">
              {carregandoCampanhas && (
                <div className="empty-state">
                  Carregando suas campanhas...
                </div>
              )}

              {!carregandoCampanhas && erroCampanhas && (
                <div className="empty-state">
                  {erroCampanhas}
                </div>
              )}

              {!carregandoCampanhas &&
                !erroCampanhas &&
                campanhasFiltradas.map((campanha) => (
                  <article className="campaign-card" key={campanha.id}>
                    <div className="campaign-banner purple">
                      <div className="banner-symbol">✦</div>
                      <span className="banner-label">D&D 5ª EDIÇÃO</span>
                      <div className="banner-decoration">✧</div>
                    </div>

                    <div className="campaign-card-content">
                      <div className="campaign-title-row">
                        <h4>{campanha.nome}</h4>
                      </div>

                      <p className="campaign-description">
                        {campanha.descricao || "Nenhuma descrição cadastrada."}
                      </p>

                      
                      <div className="campaign-meta">
                        <span>♛ Mestre: {campanha.nome_mestre}</span>
                        <span>
                          Criada em:{" "}
                          {new Date(campanha.data_criacao).toLocaleDateString("pt-BR")}
                        </span>
                      </div>

                      <div className="campaign-invite">
                        <span>
                          Código de convite: <strong>{campanha.codigo_convite}</strong>
                        </span>

                        <button
                          className="copy-invite-button"
                          onClick={() => copiarCodigoConvite(campanha)}
                        >
                          {codigoCopiadoId === campanha.id ? "Copiado!" : "Copiar código"}
                        </button>
                      </div>

                      {campanha.papel_usuario === "MESTRE" && (
                        <button
                          className="delete-campaign-button"
                          onClick={() => {
                            setErroExclusao("");
                            setCampanhaParaExcluir(campanha);
                          }}
                        >
                          Excluir campanha
                        </button>
                      )}


                      <button className="campaign-button">
                        Abrir campanha <span>→</span>
                      </button>
                    </div>
                  </article>
                ))}

  {!carregandoCampanhas &&
    !erroCampanhas &&
    campanhas.length === 0 && (
      <div className="empty-state">
        Você ainda não participa de nenhuma campanha.
      </div>
    )}

  {!carregandoCampanhas &&
    !erroCampanhas &&
    campanhas.length > 0 &&
    campanhasFiltradas.length === 0 && (
      <div className="empty-state">
        Nenhuma campanha encontrada.
      </div>
    )}

  <button
  className="new-campaign-card"
  onClick={() => {
    setErroCriacao("");
    setModalCriacaoAberto(true);
  }}
>
  <span className="new-campaign-icon">＋</span>
  <strong>Iniciar uma nova aventura</strong>
  <span>Crie uma campanha e reúna seu grupo.</span>
  </button>
</div>

          </section>

          
{campanhaParaExcluir && (
  <div className="modal-overlay">
    <div
      className="confirmation-modal"
      role="dialog"
      aria-modal="true"
      aria-labelledby="delete-modal-title"
    >
      <div className="modal-icon">!</div>

      <h3 id="delete-modal-title">Tem certeza?</h3>

      <p>
        Você está prestes a excluir a campanha{" "}
        <strong>{campanhaParaExcluir.nome}</strong>.
      </p>

      <p className="modal-warning">
        Essa ação não poderá ser desfeita. Todos os dados vinculados
        à campanha também poderão ser afetados.
      </p>

      {erroExclusao && (
        <p className="login-error" role="alert">
          {erroExclusao}
        </p>
      )}

      <div className="modal-actions">
        <button
          className="modal-cancel-button"
          onClick={() => setCampanhaParaExcluir(null)}
          disabled={excluindoCampanha}
        >
          Cancelar
        </button>

        <button
          className="modal-confirm-button"
          onClick={confirmarExclusao}
          disabled={excluindoCampanha}
        >
          {excluindoCampanha ? "Excluindo..." : "Sim, excluir"}
        </button>
      </div>
    </div>
  </div>
)}


          <footer className="page-footer">

{modalEntradaAberto && (
  <div className="modal-overlay">
    <div
      className="confirmation-modal creation-modal"
      role="dialog"
      aria-modal="true"
      aria-labelledby="join-modal-title"
    >
      <div className="modal-icon">⚔</div>

      <h3 id="join-modal-title">Entrar em campanha</h3>

      {sucessoEntrada ? (
        <>
          <p>
            Sua solicitação para participar de{" "}
            <strong>{campanhaEncontrada?.nome}</strong> foi enviada!
          </p>

          <p>
            Agora é só aguardar a aprovação do Mestre.
          </p>

          <div className="modal-actions">
            <button
              className="modal-confirm-button"
              onClick={() => setModalEntradaAberto(false)}
            >
              Entendi
            </button>
          </div>
        </>
      ) : (
        <>
          <p>
            Informe o código de convite recebido do Mestre
            para encontrar a campanha.
          </p>

          <div className="creation-form">
            <label htmlFor="codigo-convite">
              Código de convite
            </label>

            <input
              id="codigo-convite"
              type="text"
              placeholder="Ex.: A1B2C3D4E5F6"
              value={codigoConvite}
              onChange={(event) => {
                setCodigoConvite(event.target.value.toUpperCase());
                setCampanhaEncontrada(null);
                setErroEntrada("");
              }}
              maxLength={12}
            />
          </div>

          <div className="modal-actions">
          <button
            type="button"
            className="modal-cancel-button"
            onClick={buscarCampanhaConvite}
            disabled={buscandoCampanha}
          >
            {buscandoCampanha ? "Buscando..." : "Buscar campanha"}
          </button>
</div>

          {campanhaEncontrada && (
            <form onSubmit={enviarSolicitacaoEntrada}>
              <div className="campaign-found">
                <h4>{campanhaEncontrada.nome}</h4>

                <p>
                  Mestre: {campanhaEncontrada.nome_mestre}
                </p>

                <p>
                  {campanhaEncontrada.descricao ||
                    "Esta campanha não possui descrição."}
                </p>
              </div>

              <div className="creation-form">
                <label htmlFor="personagem-entrada">
                  Escolha seu personagem
                </label>

                <select
                  id="personagem-entrada"
                  value={personagemSelecionado}
                  onChange={(event) =>
                    setPersonagemSelecionado(event.target.value)
                  }
                  required
                >
                  <option value="">Selecione um personagem</option>

                  {personagensDisponiveis.map((personagem) => (
                    <option
                      key={personagem.id}
                      value={personagem.id}
                    >
                      {personagem.nome} — {personagem.raca} {personagem.classe}
                    </option>
                  ))}
                </select>

                {personagensDisponiveis.length === 0 && (
                  <p>
                    Você ainda não possui personagens cadastrados.
                  </p>
                )}
              </div>

              <div className="modal-actions">
                <button
                  type="submit"
                  className="modal-confirm-button"
                  disabled={
                    enviandoSolicitacao ||
                    personagensDisponiveis.length === 0
                  }
                >
                  {enviandoSolicitacao
                    ? "Enviando..."
                    : "Solicitar entrada"}
                </button>
              </div>
            </form>
          )}

          {erroEntrada && (
            <p className="login-error" role="alert">
              {erroEntrada}
            </p>
          )}

          <div className="modal-actions">
            <button
              type="button"
              className="modal-cancel-button"
              onClick={() => setModalEntradaAberto(false)}
              disabled={enviandoSolicitacao}
            >
              Fechar
            </button>
          </div>
        </>
      )}
    </div>
  </div>
)}

            {modalCriacaoAberto && (
  <div className="modal-overlay">
    <div
      className="confirmation-modal creation-modal"
      role="dialog"
      aria-modal="true"
      aria-labelledby="create-modal-title"
    >
      <div className="modal-icon">✦</div>

      <h3 id="create-modal-title">Nova campanha</h3>

      <p>
        Toda grande aventura começa com uma história. Defina o nome
    e registre os detalhes da sua campanha para reunir seus aventureiros.
      </p>

      <form onSubmit={salvarNovaCampanha}>
        <div className="creation-form">
          <label htmlFor="nome-campanha">
            Como se chama sua aventura?
          </label>

          <input
            id="nome-campanha"
            type="text"
            placeholder="Ex.: A Maldição de Strahd"
            value={nomeNovaCampanha}
            onChange={(event) => setNomeNovaCampanha(event.target.value)}
            maxLength={150}
            required
            autoFocus
          />

          <label htmlFor="descricao-campanha">
            Sobre esta campanha
          </label>

          <textarea
            id="descricao-campanha"
            placeholder="Descreva o cenário, a história, os objetivos dos aventureiros..."
            value={descricaoNovaCampanha}
            onChange={(event) => setDescricaoNovaCampanha(event.target.value)}
            rows={4}
          />
        </div>

        {erroCriacao && (
          <p className="login-error" role="alert">
            {erroCriacao}
          </p>
        )}

        <div className="modal-actions">
          <button
            type="button"
            className="modal-cancel-button"
            onClick={() => setModalCriacaoAberto(false)}
            disabled={salvandoCampanha}
          >
            Cancelar
          </button>

          <button
            type="submit"
            className="modal-confirm-button"
            disabled={salvandoCampanha}
          >
            {salvandoCampanha ? "Criando..." : "Criar campanha"}
          </button>
        </div>
      </form>
    </div>
  </div>
)}
            <span>COMBATFORGE</span>
            <span>Que suas histórias sejam lendárias.</span>
          </footer>
        </section>
      </main>
    </div>
  );
}


function App() {
  const [usuario, setUsuario] = useState<Usuario | null>(null);
  const [verificandoSessao, setVerificandoSessao] = useState(true);

  useEffect(() => {
    async function verificarSessao() {
      try {
        const usuarioAtual = await obterUsuarioAtual();
        setUsuario(usuarioAtual);
      } catch {
        sair();
        setUsuario(null);
      } finally {
        setVerificandoSessao(false);
      }
    }

    verificarSessao();
  }, []);

  function fazerLogout() {
    sair();
    setUsuario(null);
  }

  if (verificandoSessao) {
    return (
      <div className="loading-screen">
        Carregando CombatForge...
      </div>
    );
  }

  if (!usuario) {
    return <Login onLogin={setUsuario} />;
  }

  return (
    <Dashboard
      usuario={usuario}
      onLogout={fazerLogout}
    />
  );
}

export default App;
