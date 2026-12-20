type VisaBrandMarkProps = {
  className?: string;
};

/**
 * Serve Visa's blue Brand Mark locally so it also loads offline.
 * Source: https://cdn.visa.com/v2/assets/images/logos/visa/blue/logo.png
 */
export function VisaBrandMark({ className = "" }: VisaBrandMarkProps) {
  return (
    <img
      className={`visa-brand-mark ${className}`.trim()}
      src="/visa-brand-mark.png"
      alt="Visa"
      width="208"
      height="68"
      draggable="false"
    />
  );
}
