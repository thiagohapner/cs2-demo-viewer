import type * as React from 'react';
type Children = { children?: React.ReactNode };
export type GameIconName = 'smoke' | 'flash' | 'he' | 'molotov' | 'incendiary' | 'fire' | 'decoy' | 'c4' | 'kill' | 'death';

/** Primary is the black pill (white in dark theme); one per view. 'stage' variants sit on the map. */
export interface ButtonProps extends Children { variant?: 'primary' | 'secondary' | 'outline' | 'ghost' | 'stage' | 'stage-solid'; size?: 'sm' | 'md' | 'lg'; icon?: string; iconRight?: string; href?: string; type?: 'button' | 'submit'; disabled?: boolean; title?: string; onClick?: () => void; className?: string }
export declare function Button(props: ButtonProps): React.ReactElement;
/** Round icon-only button. label is required: it becomes aria-label and the tooltip. */
export interface IconButtonProps { icon?: string; label: string; variant?: 'sunken' | 'raised' | 'primary' | 'ghost' | 'stage' | 'stage-solid'; size?: 'sm' | 'md' | 'lg'; disabled?: boolean; onClick?: () => void; className?: string }
export declare function IconButton(props: IconButtonProps): React.ReactElement;
export interface SegmentedItem { value: string; label: React.ReactNode; icon?: string }
/** Pill tab group: top nav, layer toggles, time filters. Controlled (value) or uncontrolled (defaultValue). */
export interface SegmentedProps { items: SegmentedItem[]; value?: string; defaultValue?: string; onChange?: (value: string) => void; surface?: 'page' | 'stage'; label?: string; className?: string }
export declare function Segmented(props: SegmentedProps): React.ReactElement;
export interface TagProps extends Children { tone?: 'neutral' | 'raised' | 'accent' | 'inverse' | 'outline' | 'ct' | 't' | 'stage'; icon?: string; className?: string }
export declare function Tag(props: TagProps): React.ReactElement;
export interface CardProps extends Children { title?: React.ReactNode; eyebrow?: React.ReactNode; onOpen?: () => void; action?: React.ReactNode; size?: 'md' | 'xl'; className?: string; style?: React.CSSProperties }
export declare function Card(props: CardProps): React.ReactElement;
export interface GlassProps extends Children { surface?: 'page' | 'stage' | 'stage-light'; strong?: boolean; shape?: 'panel' | 'pill'; as?: string; className?: string; style?: React.CSSProperties }
export declare function Glass(props: GlassProps): React.ReactElement;
export interface StatTileProps extends Children { label: React.ReactNode; value: React.ReactNode; delta?: number | string; icon?: string; gameIcon?: boolean; bars?: number[]; highlight?: number; reflect?: boolean | number[]; compact?: boolean; dim?: boolean; action?: React.ReactNode; className?: string }
export declare function StatTile(props: StatTileProps): React.ReactElement;
export interface TickBarsProps { values: number[]; highlight?: number; reflect?: boolean | number[]; height?: number; label?: string; className?: string }
export declare function TickBars(props: TickBarsProps): React.ReactElement;
export interface MeterProps { value: number; max?: number; label?: React.ReactNode; valueText?: string; showValue?: boolean; scale?: React.ReactNode[]; ticks?: boolean; tone?: 'accent' | 'inverse'; className?: string }
export declare function Meter(props: MeterProps): React.ReactElement;
export interface RingProps { value: number; caption?: string; size?: number; stroke?: number; className?: string }
export declare function Ring(props: RingProps): React.ReactElement;
export interface PlayerRowProps { name: string; kills: number; deaths: number; side?: 'ct' | 't'; sub?: React.ReactNode; photo?: string; selected?: boolean; onClick?: () => void; className?: string }
export declare function PlayerRow(props: PlayerRowProps): React.ReactElement;
export interface EventItemProps extends Children { time: string; icon: GameIconName; who?: string; side?: 'ct' | 't'; meta?: React.ReactNode; past?: boolean; current?: boolean; onClick?: () => void; className?: string }
export declare function EventItem(props: EventItemProps): React.ReactElement;
export interface PlaybackBarProps { round: number; rounds: Array<'ct' | 't'>; time: string; progress: number; playing?: boolean; onToggle?: () => void }
export declare function PlaybackBar(props: PlaybackBarProps): React.ReactElement;
export interface DataTableColumn { key: string; label: React.ReactNode; numeric?: boolean; render?: (value: any, row: any) => React.ReactNode }
export interface DataTableProps { columns: DataTableColumn[]; rows: Record<string, any>[]; selected?: number; onSelect?: (index: number) => void; className?: string }
export declare function DataTable(props: DataTableProps): React.ReactElement;
export interface GameIconProps { name: GameIconName; set?: 'panel' | 'map'; chip?: boolean; size?: number; color?: string; tone?: 'util' | 'ink'; label?: string }
export declare function GameIcon(props: GameIconProps): React.ReactElement;
export interface IconProps { name: string; size?: number; label?: string; className?: string }
export declare function Icon(props: IconProps): React.ReactElement;
/** The map stage: the stage gradient (pale sage in light theme, slate in dark), the radar in greyscale, and an overlay for glass controls positioned by the consumer. */
export interface MapStageProps { src?: string; alt?: string; height?: number | string; mapInset?: string; style?: React.CSSProperties; className?: string; children?: React.ReactNode }
export declare function MapStage(props: MapStageProps): React.ReactElement;
/** A formatted number with its secondary part dimmed: decimals and units, and money after the thousands. Times and plain counts stay whole. */
export interface NumProps { value: React.ReactNode; dim?: boolean; className?: string }
export declare function Num(props: NumProps): React.ReactElement;
/** The map name set large and light directly on the bare stage, with an optional caption. */
export interface MapTitleProps { name: string; caption?: React.ReactNode; size?: 'xl' | 'l'; as?: 'h1' | 'h2' | 'div'; style?: React.CSSProperties; className?: string }
export declare function MapTitle(props: MapTitleProps): React.ReactElement;
export interface LogoProps { size?: number; tone?: 'ink' | 'inverse'; wordmark?: boolean; className?: string }
export declare function Logo(props: LogoProps): React.ReactElement;
declare global { interface Window { RadarLab: { Button: typeof Button; IconButton: typeof IconButton; Segmented: typeof Segmented; Tag: typeof Tag; Card: typeof Card; Glass: typeof Glass; StatTile: typeof StatTile; TickBars: typeof TickBars; Meter: typeof Meter; Ring: typeof Ring; PlayerRow: typeof PlayerRow; EventItem: typeof EventItem; PlaybackBar: typeof PlaybackBar; DataTable: typeof DataTable; GameIcon: typeof GameIcon; Icon: typeof Icon; Logo: typeof Logo; MapStage: typeof MapStage; MapTitle: typeof MapTitle; Num: typeof Num; dimParts: (value: string) => [string, string] | null; icons: { panel: string[]; map: string[] } } } }
