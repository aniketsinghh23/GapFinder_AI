import React from 'react';
import projectLogo from '../assets/Minimal Forest Green GFAI Logo.png';

/**
 * Reusable GapFinder AI project logo badge sourced from src/assets.
 */
export default function BrandLogo({ size = 34, className = '' }) {
  return (
    <span
      className={`project-logo-badge ${className}`.trim()}
      style={{ width: size, height: size }}
    >
      <img
        src={projectLogo}
        alt="GapFinder AI logo"
        className="project-logo-img"
      />
    </span>
  );
}
