import {Composition, staticFile} from 'remotion';
import {Hikoya} from './Hikoya';
import {FPS, Loyiha, rejaTuz} from './reja';

const OLCHAM: Record<string, [number, number]> = {
	'16:9': [1920, 1080],
	'9:16': [1080, 1920],
	'1:1': [1080, 1080],
	'4:5': [1080, 1350],
};

export const Root: React.FC = () => (
	<Composition
		id="Hikoya"
		component={Hikoya}
		fps={FPS}
		width={1920}
		height={1080}
		durationInFrames={FPS * 10}
		defaultProps={{loyiha: null as Loyiha | null}}
		calculateMetadata={async () => {
			const loyiha: Loyiha = await fetch(staticFile('loyiha.json')).then((r) => r.json());
			const [width, height] = OLCHAM[loyiha.format] ?? OLCHAM['16:9'];
			return {props: {loyiha}, width, height, durationInFrames: rejaTuz(loyiha).jamiKadr};
		}}
	/>
);
