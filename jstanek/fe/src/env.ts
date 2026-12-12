import { defineEnvVars } from '@sveltejs/kit/env';

export const variables = defineEnvVars({
	ENV_FRONTEND_API_PATH: { static: true },
	ENV_FRONTEND_WS_PATH: { static: true }
});
