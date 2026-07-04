import React, { useState, useEffect } from 'react';
import { useLocation, useNavigate, Link } from 'react-router-dom';
import { getErrorMessage, verifyRegistrationOtp, sendRegistrationOtp, sendForgotPasswordOtp } from '../../services/stockService';
import './Auth.css';

const VerifyOtpPage = () => {
  const [otp, setOtp] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [resendStatus, setResendStatus] = useState('');
  const navigate = useNavigate();
  const location = useLocation();
  const email = location.state?.email;
  const from = location.state?.from; // 'register' or 'forgot-password'

  useEffect(() => {
    if (!email) {
      navigate('/login');
    }
  }, [email, navigate]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      // In a real app, you'd have a separate verify for forgot password
      await verifyRegistrationOtp(email, otp);
      if (from === 'register') {
        navigate('/create-password', { state: { email } });
      } else { // from 'forgot-password'
        navigate('/reset-password', { state: { email, otp } });
      }
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const handleResend = async () => {
    setResendStatus('Sending...');
    setError('');
    try {
      if (from === 'register') {
        await sendRegistrationOtp(email);
      } else {
        await sendForgotPasswordOtp(email);
      }
      setResendStatus('A new OTP has been sent.');
    } catch (err) {
      setError(getErrorMessage(err));
      setResendStatus('');
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-card">
        <h1 className="auth-title">Verify your email</h1>
        <p className="auth-subtitle">Enter the 6-digit code sent to {email}.</p>
        <form onSubmit={handleSubmit} className="auth-form">
          {error && <p className="auth-error">{error}</p>}
          {resendStatus && <p className="auth-success">{resendStatus}</p>}
          <div className="input-group">
            <label htmlFor="otp">Verification Code</label>
            <input
              type="text"
              id="otp"
              value={otp}
              onChange={(e) => setOtp(e.target.value.replace(/\D/g, ''))}
              placeholder="123456"
              maxLength="6"
              required
            />
          </div>
          <button type="submit" className="auth-button" disabled={loading || otp.length !== 6}>
            {loading ? 'Verifying...' : 'Verify OTP'}
          </button>
        </form>
        <div className="auth-links">
          <span>Didn't receive a code? </span>
          <button onClick={handleResend} className="link-button">Resend OTP</button>
        </div>
        <div className="auth-links">
          <Link to="/login">Back to Login</Link>
        </div>
      </div>
    </div>
  );
};

export default VerifyOtpPage;