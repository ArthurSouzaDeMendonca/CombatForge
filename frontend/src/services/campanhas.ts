
const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

function obterToken(): string {
  const token = localStorage.getItem("combatforge_token");

  if (!token) {
    throw new Error("Sua sessão expirou. Entre novamente.");
  }

  return token;
}

async function tratarResposta<T>(resposta: Response): Promise<T> {
  const resultado = await resposta.json().catch(() => null);

  if (!resposta.ok) {
    throw new Error(
      typeof resultado?.detail === "string"
        ? resultado.detail
        : "Não foi possível concluir a operação.",
    );
  }

  return resultado as T;
}

export type Campanha = {
  id: number;
  nome: string;
  nome_mestre: string;
  descricao: string | null;
  data_criacao: string;
  codigo_convite: string;
  papel_usuario: string | null;
};

export type CampanhaEncontrada = {
  id: number;
  nome: string;
  nome_mestre: string;
  descricao: string | null;
};

export type Personagem = {
  id: number;
  nome: string;
  raca: string;
  classe: string;
};

export type SolicitacaoCampanha = {
  id: number;
  campanha_id: number;
  status: string;
  data_criacao: string;
};

export async function listarCampanhas(): Promise<Campanha[]> {
  const resposta = await fetch(`${API_URL}/campanhas/`, {
    headers: {
      Authorization: `Bearer ${obterToken()}`,
    },
  });

  return tratarResposta<Campanha[]>(resposta);
}

export async function excluirCampanha(campanhaId: number): Promise<void> {
  const resposta = await fetch(`${API_URL}/campanhas/${campanhaId}`, {
    method: "DELETE",
    headers: {
      Authorization: `Bearer ${obterToken()}`,
    },
  });

  if (!resposta.ok) {
    const resultado = await resposta.json().catch(() => null);
    throw new Error(resultado?.detail || "Não foi possível excluir a campanha.");
  }
}

export async function criarCampanha(
  nome: string,
  descricao: string | null,
): Promise<Campanha> {
  const resposta = await fetch(`${API_URL}/campanhas/`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${obterToken()}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ nome, descricao }),
  });

  return tratarResposta<Campanha>(resposta);
}

export async function buscarCampanhaPorCodigo(
  codigo: string,
): Promise<CampanhaEncontrada> {
  const resposta = await fetch(
    `${API_URL}/campanhas/buscar/${encodeURIComponent(codigo.trim())}`,
    {
      headers: {
        Authorization: `Bearer ${obterToken()}`,
      },
    },
  );

  return tratarResposta<CampanhaEncontrada>(resposta);
}

export async function listarMeusPersonagens(): Promise<Personagem[]> {
  const resposta = await fetch(`${API_URL}/personagens/`, {
    headers: {
      Authorization: `Bearer ${obterToken()}`,
    },
  });

  return tratarResposta<Personagem[]>(resposta);
}

export async function solicitarEntradaCampanha(
  codigoConvite: string,
  personagemId: number,
): Promise<SolicitacaoCampanha> {
  const resposta = await fetch(`${API_URL}/campanhas/solicitar`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${obterToken()}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      codigo_convite: codigoConvite.trim(),
      personagem_id: personagemId,
    }),
  });

  return tratarResposta<SolicitacaoCampanha>(resposta);
}
